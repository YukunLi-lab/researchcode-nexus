/**
 * ResearchCode Nexus — WebSocket Hooks
 *
 * Manages WebSocket connections for:
 * - Agent streaming (real-time token/status output from agents)
 * - Collaborative editing (Yjs document sync + awareness)
 */

import { useCallback, useEffect, useRef, useState } from "react";
import type { AgentStreamEvent } from "@/types/api";

// =============================================================================
// Agent Streaming
// =============================================================================

interface UseAgentStreamOptions {
  runId: string;
  onToken?: (token: string) => void;
  onStatus?: (status: string) => void;
  onProgress?: (progress: number, message: string) => void;
  onApprovalRequired?: (data: unknown) => void;
  onComplete?: (data: unknown) => void;
  onError?: (error: string) => void;
}

export function useAgentStream(options: UseAgentStreamOptions) {
  const { runId, onToken, onStatus, onProgress, onApprovalRequired, onComplete, onError } = options;
  const wsRef = useRef<WebSocket | null>(null);
  const [isConnected, setIsConnected] = useState(false);

  const connect = useCallback(() => {
    if (typeof window === "undefined") return;

    const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
    const wsUrl = `${protocol}//${window.location.host}/api/v1/agents/ws/${runId}`;

    const ws = new WebSocket(wsUrl);
    wsRef.current = ws;

    ws.onopen = () => setIsConnected(true);

    ws.onmessage = (event) => {
      try {
        const msg: AgentStreamEvent = JSON.parse(event.data);

        switch (msg.event_type) {
          case "token":
            onToken?.(msg.data.content || "");
            break;
          case "status":
            onStatus?.(msg.data.status || "");
            break;
          case "progress":
            onProgress?.(msg.data.progress || 0, msg.data.message || "");
            break;
          case "approval_required":
            onApprovalRequired?.(msg.data);
            break;
          case "complete":
            onComplete?.(msg.data);
            break;
          case "error":
            onError?.(msg.data.error || "Unknown error");
            break;
        }
      } catch {
        // Ignore parse errors
      }
    };

    ws.onerror = () => {
      onError?.("WebSocket connection error");
    };

    ws.onclose = () => {
      setIsConnected(false);
    };

    return ws;
  }, [runId, onToken, onStatus, onProgress, onApprovalRequired, onComplete, onError]);

  const disconnect = useCallback(() => {
    wsRef.current?.close();
    wsRef.current = null;
    setIsConnected(false);
  }, []);

  useEffect(() => {
    return () => {
      wsRef.current?.close();
    };
  }, []);

  const sendApproval = useCallback(
    (approved: boolean, modifications?: Record<string, unknown>) => {
      if (wsRef.current?.readyState === WebSocket.OPEN) {
        wsRef.current.send(
          JSON.stringify({ type: "approval", approved, modifications }),
        );
      }
    },
    [],
  );

  return { connect, disconnect, sendApproval, isConnected };
}

// =============================================================================
// Collaboration (Yjs-ready)
// =============================================================================

interface UseCollaborationOptions {
  pipelineId: string;
  token: string;
  onAwarenessUpdate?: (awareness: Record<string, unknown>) => void;
  onDocumentSync?: (update: string) => void;
  onUserJoined?: (userId: string) => void;
  onUserLeft?: (userId: string) => void;
}

export function useCollaboration(options: UseCollaborationOptions) {
  const {
    pipelineId,
    token,
    onAwarenessUpdate,
    onDocumentSync,
    onUserJoined,
    onUserLeft,
  } = options;
  const wsRef = useRef<WebSocket | null>(null);

  const connect = useCallback(() => {
    if (typeof window === "undefined") return;

    const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
    const wsUrl = `${protocol}//${window.location.host}/api/v1/collaboration/ws/${pipelineId}?token=${token}`;

    const ws = new WebSocket(wsUrl);
    wsRef.current = ws;

    ws.onmessage = (event) => {
      try {
        const msg = JSON.parse(event.data);

        switch (msg.type) {
          case "init":
            // Connection established
            break;
          case "awareness_update":
            onAwarenessUpdate?.(msg.awareness || {});
            break;
          case "sync":
            onDocumentSync?.(msg.update || "");
            break;
          case "user_joined":
            onUserJoined?.(msg.user_id);
            break;
          case "user_left":
            onUserLeft?.(msg.user_id);
            break;
        }
      } catch {
        // Ignore parse errors
      }
    };

    return ws;
  }, [pipelineId, token, onAwarenessUpdate, onDocumentSync, onUserJoined, onUserLeft]);

  const disconnect = useCallback(() => {
    wsRef.current?.close();
    wsRef.current = null;
  }, []);

  const sendAwareness = useCallback((awareness: Record<string, unknown>) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ type: "awareness_update", awareness }));
    }
  }, []);

  const sendCursor = useCallback((cursor: { x: number; y: number; nodeId?: string }) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ type: "cursor", cursor }));
    }
  }, []);

  useEffect(() => {
    return () => {
      wsRef.current?.close();
    };
  }, []);

  return { connect, disconnect, sendAwareness, sendCursor };
}
