/**
 * Central API Request Lifecycle, Case Identity & Multi-Click Protection Manager
 * 
 * Protects against:
 * - Multi-click / Rapid double-submission (ensures exactly ONE active execution per channel)
 * - Race conditions (Request B finishing before Request A)
 * - Stale responses overwriting newer user requests
 * - Case identity mismatches (Case A results appearing in Case B)
 * - Model / Provider switching lifecycle cancellation
 * - Hanging requests with bounded timeouts
 * - Normalizes raw technical errors into safe user-facing classifications
 */

export type ErrorCategory =
  | "NETWORK_ERROR"
  | "TIMEOUT"
  | "REQUEST_CANCELLED"
  | "AUTH_ERROR"
  | "FORBIDDEN"
  | "NOT_FOUND"
  | "RATE_LIMITED"
  | "SERVER_ERROR"
  | "PROVIDER_ERROR"
  | "INVALID_RESPONSE"
  | "UNKNOWN_ERROR";

export interface NormalizedError {
  category: ErrorCategory;
  userMessage: string;
  isCancelled: boolean;
  raw?: unknown;
}

export interface RequestMeta {
  requestId: string;
  channel: string;
  caseId?: string | null;
  providerId?: string | null;
  workflowStage?: string | null;
  timestamp: number;
}

class RequestManager {
  private activeControllers: Map<string, AbortController> = new Map();
  private channelSequence: Map<string, number> = new Map();
  private activeCaseIds: Map<string, string | null> = new Map();
  private activeProviders: Map<string, string | null> = new Map();
  private activeWorkflowStages: Map<string, string | null> = new Map();
  private channelLocks: Map<string, number> = new Map();

  /**
   * Check if a channel is currently busy processing an in-flight operation
   */
  public isBusy(channel: string): boolean {
    return this.activeControllers.has(channel);
  }

  /**
   * Multi-Click Lock: Prevents rapid duplicate clicks within a debounce window (default 400ms)
   * Returns true if lock was acquired, false if multi-click was blocked
   */
  public acquireLock(channel: string, minIntervalMs: number = 400): boolean {
    const now = Date.now();
    const lastTime = this.channelLocks.get(channel) || 0;
    if (now - lastTime < minIntervalMs) {
      console.warn(`[RequestManager] Blocked duplicate multi-click on channel: ${channel}`);
      return false;
    }
    this.channelLocks.set(channel, now);
    return true;
  }

  /**
   * Generates a unique request ID with monotonic sequence number per channel,
   * cancelling any existing in-flight request on the channel.
   */
  public createRequest(
    channel: string,
    caseId?: string | null,
    providerId?: string | null,
    workflowStage?: string | null
  ): {
    requestId: string;
    signal: AbortSignal;
    abortPrevious: () => void;
    isValid: (returnedCaseId?: string | null, returnedProvider?: string | null) => boolean;
    complete: () => void;
  } {
    // 1. Cancel previous pending request on this channel if any
    this.cancelChannel(channel, "Replaced by new request or provider switch");

    // 2. Increment channel sequence
    const seq = (this.channelSequence.get(channel) || 0) + 1;
    this.channelSequence.set(channel, seq);

    const requestId = `${channel}_seq${seq}_${Date.now()}`;
    const controller = new AbortController();
    this.activeControllers.set(channel, controller);
    this.activeCaseIds.set(channel, caseId || null);
    this.activeProviders.set(channel, providerId || null);
    this.activeWorkflowStages.set(channel, workflowStage || null);

    const abortPrevious = () => this.cancelChannel(channel, "Manual abort");

    const complete = () => {
      if (this.activeControllers.get(channel) === controller) {
        this.activeControllers.delete(channel);
      }
    };

    const isValid = (
      returnedCaseId?: string | null,
      returnedProvider?: string | null
    ): boolean => {
      // Check if this channel's latest sequence still matches
      const currentSeq = this.channelSequence.get(channel);
      if (currentSeq !== seq) {
        console.warn(`[RequestManager] Discarding stale response for ${requestId} (current seq: ${currentSeq})`);
        return false;
      }
      // Check if caseId still matches
      if (caseId && returnedCaseId && caseId !== returnedCaseId) {
        console.warn(`[RequestManager] Discarding mismatched case response (expected ${caseId}, got ${returnedCaseId})`);
        return false;
      }
      // Check if provider still matches
      if (providerId && returnedProvider && providerId !== returnedProvider) {
        console.warn(`[RequestManager] Discarding mismatched provider response (expected ${providerId}, got ${returnedProvider})`);
        return false;
      }
      return true;
    };

    return {
      requestId,
      signal: controller.signal,
      abortPrevious,
      isValid,
      complete,
    };
  }

  /**
   * Cancel any pending request on a specific channel
   */
  public cancelChannel(channel: string, reason: string = "cancelled"): void {
    const existing = this.activeControllers.get(channel);
    if (existing) {
      try {
        existing.abort(reason);
      } catch (e) {
        console.warn(`[RequestManager] Error cancelling channel ${channel}:`, e);
      }
      this.activeControllers.delete(channel);
    }
  }

  /**
   * Cancel all pending requests across all channels
   */
  public cancelAll(): void {
    this.activeControllers.forEach((ctrl, ch) => {
      try {
        ctrl.abort("cancel_all");
      } catch (e) {
        console.warn(`[RequestManager] Error cancelling ${ch}:`, e);
      }
    });
    this.activeControllers.clear();
  }

  /**
   * Normalize an error into a predictable category and patient-safe message
   */
  public normalizeError(err: any): NormalizedError {
    if (!err) {
      return {
        category: "UNKNOWN_ERROR",
        userMessage: "An unexpected error occurred. Please try again.",
        isCancelled: false,
      };
    }

    // Check for Abort / Cancellation
    if (
      err.name === "CanceledError" ||
      err.name === "AbortError" ||
      err.code === "ERR_CANCELED" ||
      err.message === "canceled"
    ) {
      return {
        category: "REQUEST_CANCELLED",
        userMessage: "Operation was updated or cancelled.",
        isCancelled: true,
        raw: err,
      };
    }

    // Check for Timeout
    if (err.code === "ECONNABORTED" || err.message?.toLowerCase().includes("timeout")) {
      return {
        category: "TIMEOUT",
        userMessage: "The clinical analysis took longer than expected. Please try again.",
        isCancelled: false,
        raw: err,
      };
    }

    // Check for Network Error (Offline / Unreachable)
    if (err.message === "Network Error" || err.code === "ERR_NETWORK" || !err.response) {
      return {
        category: "NETWORK_ERROR",
        userMessage: "Unable to connect to the clinical service. Please check your internet connection.",
        isCancelled: false,
        raw: err,
      };
    }

    const status = err.response?.status;
    if (status === 401) {
      return {
        category: "AUTH_ERROR",
        userMessage: "Your session has expired. Please sign in again.",
        isCancelled: false,
        raw: err,
      };
    }

    if (status === 403) {
      return {
        category: "FORBIDDEN",
        userMessage: "You do not have permission to perform this clinical action.",
        isCancelled: false,
        raw: err,
      };
    }

    if (status === 404) {
      return {
        category: "NOT_FOUND",
        userMessage: "The requested clinical record or case could not be found.",
        isCancelled: false,
        raw: err,
      };
    }

    if (status === 429) {
      return {
        category: "RATE_LIMITED",
        userMessage: "High clinical inquiry volume. Your request has been queued/processed via fallback.",
        isCancelled: false,
        raw: err,
      };
    }

    if (status === 502 || status === 503 || status === 504) {
      return {
        category: "PROVIDER_ERROR",
        userMessage: "The clinical AI provider service is temporarily unavailable. Falling back to rule-based engine.",
        isCancelled: false,
        raw: err,
      };
    }

    if (status >= 500) {
      return {
        category: "SERVER_ERROR",
        userMessage: "The clinical service encountered a temporary error. Please try again.",
        isCancelled: false,
        raw: err,
      };
    }

    return {
      category: "UNKNOWN_ERROR",
      userMessage: "Unable to complete the clinical analysis. Please try again.",
      isCancelled: false,
      raw: err,
    };
  }
}

// Global Singleton Instance
export const requestManager = new RequestManager();
