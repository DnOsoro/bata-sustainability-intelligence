"use client";

import {
  useEffect,
  useRef,
  useState,
  type ChangeEvent,
  type FormEvent,
} from "react";
import {
  fetchApi,
  postApi,
  postFileApi,
  postPcmStreamApi,
} from "@/lib/api";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { prepareSpeechText } from "@/lib/speech";
import {
  ArrowUp,
  ChevronDown,
  Menu,
  MessageSquare,
  Mic,
  LoaderCircle,
  Volume2,
  Square,
  MoreHorizontal,
  Paperclip,
  Pencil,
  Plus,
  Trash2,
  X,
} from "lucide-react";
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

type ChartPoint = {
  label: string;
  value: number;
};

type ChartSpec = {
  type: "bar" | "horizontal_bar" | "line" | "area" | "doughnut" | "pie" | "scatter" | "grouped_bar" | "stacked_bar";
  title: string;
  x_label: string;
  y_label: string;
  data: ChartPoint[];
  image_base64?: string;
};

type Message = {
  id: string;
  role: "user" | "assistant";
  content: string;
  charts?: ChartSpec[];
};

const CHART_COLORS = [
  "#C8102E",
  "#E6A0AA",
  "#333333",
  "#D9A441",
  "#8296A8",
  "#A8B5A2",
];

function AssistantChart({ chart }: { chart: ChartSpec }) {
  const data = chart.data ?? [];

  if (chart.image_base64) {
    return (
      <section className="gpt-chart-card">
        <h3 className="gpt-chart-title">{chart.title}</h3>
        <img
          src={`data:image/png;base64,${chart.image_base64}`}
          alt={chart.title}
          style={{ width: "100%", height: "auto", borderRadius: 8 }}
        />
        <p className="gpt-chart-axis">
          {chart.x_label} · {chart.y_label}
        </p>
      </section>
    );
  }

  if (!data.length) {
    return (
      <section className="gpt-chart-card">
        <h3>{chart.title}</h3>
        <p className="gpt-chart-empty">No chart data is available.</p>
      </section>
    );
  }

  const horizontal = chart.type === "horizontal_bar";

  return (
    <section className="gpt-chart-card">
      <h3 className="gpt-chart-title">{chart.title}</h3>
      <div className="gpt-chart-container">
        <ResponsiveContainer width="100%" height="100%">
          {chart.type === "doughnut" ? (
            <PieChart>
              <Pie
                data={data}
                dataKey="value"
                nameKey="label"
                cx="50%"
                cy="48%"
                innerRadius={58}
                outerRadius={95}
                paddingAngle={3}
                label={({ name, percent }) =>
                  `${name ?? ""} ${((percent ?? 0) * 100).toFixed(1)}%`
                }
              >
                {data.map((entry, index) => (
                  <Cell
                    key={`${entry.label}-${index}`}
                    fill={CHART_COLORS[index % CHART_COLORS.length]}
                  />
                ))}
              </Pie>
              <Tooltip />
              <Legend />
            </PieChart>
          ) : chart.type === "line" ? (
            <LineChart data={data} margin={{ top: 12, right: 18, left: 8, bottom: 48 }}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis
                dataKey="label"
                angle={-35}
                textAnchor="end"
                interval={0}
                height={65}
              />
              <YAxis />
              <Tooltip />
              <Legend />
              <Line
                type="monotone"
                dataKey="value"
                name={chart.y_label}
                stroke="#C8102E"
                strokeWidth={3}
                activeDot={{ r: 6 }}
              />
            </LineChart>
          ) : chart.type === "area" ? (
            <AreaChart data={data} margin={{ top: 12, right: 18, left: 8, bottom: 48 }}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis
                dataKey="label"
                angle={-35}
                textAnchor="end"
                interval={0}
                height={65}
              />
              <YAxis />
              <Tooltip />
              <Legend />
              <Area
                type="monotone"
                dataKey="value"
                name={chart.y_label}
                stroke="#C8102E"
                fill="#E6A0AA"
                fillOpacity={0.55}
              />
            </AreaChart>
          ) : (
            <BarChart
              data={data}
              layout={horizontal ? "vertical" : "horizontal"}
              margin={{ top: 12, right: 18, left: 12, bottom: horizontal ? 12 : 48 }}
            >
              <CartesianGrid strokeDasharray="3 3" />
              {horizontal ? (
                <>
                  <XAxis type="number" />
                  <YAxis
                    type="category"
                    dataKey="label"
                    width={110}
                    tick={{ fontSize: 11 }}
                  />
                </>
              ) : (
                <>
                  <XAxis
                    dataKey="label"
                    angle={-35}
                    textAnchor="end"
                    interval={0}
                    height={65}
                  />
                  <YAxis />
                </>
              )}
              <Tooltip />
              <Legend />
              <Bar
                dataKey="value"
                name={chart.y_label}
                fill="#C8102E"
                radius={[5, 5, 0, 0]}
              />
            </BarChart>
          )}
        </ResponsiveContainer>
      </div>
      <p className="gpt-chart-axis">
        {chart.x_label} · {chart.y_label}
      </p>
    </section>
  );
}

type Voice = {
  id: string;
  label: string;
  kind?: string;
};

type Attachment = {
  filename: string;
  text: string;
  characters: number;
};

type Conversation = {
  id: string;
  title: string;
  messages: Message[];
};

const CHAT_STORAGE_KEY = "bata-ai-conversations-v1";

export default function AIAssistant() {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeId, setActiveId] = useState<string | null>(null);
  const [draft, setDraft] = useState("");
  const [attachment, setAttachment] = useState<Attachment | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [attachmentError, setAttachmentError] = useState("");
  const [isSending, setIsSending] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [voices, setVoices] = useState<Voice[]>([]);
  const [selectedVoice, setSelectedVoice] = useState("");
  const [voicesLoading, setVoicesLoading] = useState(true);
  const [voiceError, setVoiceError] = useState("");
  const [menuId, setMenuId] = useState<string | null>(null);
  const [renamingId, setRenamingId] = useState<string | null>(null);
  const [renameValue, setRenameValue] = useState("");

  const [speakingMessageId, setSpeakingMessageId] = useState<string | null>(null);
  const [loadingSpeechId, setLoadingSpeechId] = useState<string | null>(null);
  const [speechError, setSpeechError] = useState<{
    messageId: string;
    message: string;
  } | null>(null);
  const [isListening, setIsListening] = useState(false);
  const [micError, setMicError] = useState("");
  const recognitionRef = useRef<{
    stop: () => void;
  } | null>(null);

  const [chatHydrated, setChatHydrated] = useState(false);

  useEffect(() => {
    try {
      const saved = window.localStorage.getItem(CHAT_STORAGE_KEY);

      if (saved) {
        const parsed = JSON.parse(saved) as {
          conversations?: unknown;
          activeId?: unknown;
        };

        if (Array.isArray(parsed.conversations)) {
          const restored = parsed.conversations.filter(
            (item): item is Conversation =>
              item !== null &&
              typeof item === "object" &&
              typeof item.id === "string" &&
              typeof item.title === "string" &&
              Array.isArray(item.messages),
          );

          // eslint-disable-next-line react-hooks/set-state-in-effect
          setConversations(restored);

          const savedActiveId =
            typeof parsed.activeId === "string" ? parsed.activeId : null;

          setActiveId(
            restored.some((conversation) => conversation.id === savedActiveId)
              ? savedActiveId
              : null,
          );
        }
      }
    } catch (error) {
      console.error("Unable to restore AI conversations:", error);
    } finally {
      setChatHydrated(true);
    }
  }, []);

  useEffect(() => {
    if (!chatHydrated) return;

    try {
      window.localStorage.setItem(
        CHAT_STORAGE_KEY,
        JSON.stringify({ conversations, activeId }),
      );
    } catch (error) {
      console.error("Unable to save AI conversations:", error);
    }
  }, [conversations, activeId, chatHydrated]);

  const speechRequestIdRef = useRef(0);
  const speechAbortControllerRef = useRef<AbortController | null>(null);
  const pcmReaderRef = useRef<ReadableStreamDefaultReader<Uint8Array> | null>(null);
  const audioContextRef = useRef<AudioContext | null>(null);
  const pcmSourcesRef = useRef<Set<AudioBufferSourceNode>>(new Set());
  const activeSpeechMessageRef = useRef<string | null>(null);
  const nextPcmStartTimeRef = useRef(0);
  const speechStreamFinishedRef = useRef(false);

  useEffect(() => {
    let cancelled = false;

    async function loadVoices() {
      try {
        const result = await fetchApi<{ voices: Voice[] }>(
          "/api/v1/voices"
        );

        if (!cancelled) {
          setVoices(result.voices);
          setSelectedVoice((current) =>
            current ||
            result.voices.find((voice) => voice.id === "male3")?.id ||
            result.voices[0]?.id ||
            ""
          );
          setVoiceError("");
        }
      } catch (error) {
        if (!cancelled) {
          setVoiceError(
            error instanceof Error
              ? error.message
              : "Unable to load voices."
          );
        }
      } finally {
        if (!cancelled) {
          setVoicesLoading(false);
        }
      }
    }

    loadVoices();

    return () => {
      cancelled = true;
    };
  }, []);

  const activeConversation =
    conversations.find((item) => item.id === activeId) ?? null;

  function createChat() {
    const id = crypto.randomUUID();

    setConversations((current) => [
      { id, title: "New chat", messages: [] },
      ...current,
    ]);
    setActiveId(id);
    setDraft("");
    setMenuId(null);
  }

  function deleteChat(id: string) {
    setConversations((current) =>
      current.filter((conversation) => conversation.id !== id),
    );

    if (activeId === id) {
      setActiveId(null);
      setDraft("");
    }

    setMenuId(null);
  }

  function beginRename(conversation: Conversation) {
    setRenamingId(conversation.id);
    setRenameValue(conversation.title);
    setMenuId(null);
  }

  function saveRename(id: string) {
    const title = renameValue.trim();

    if (title) {
      setConversations((current) =>
        current.map((conversation) =>
          conversation.id === id ? { ...conversation, title } : conversation,
        ),
      );
    }

    setRenamingId(null);
  }

  async function handleAttachmentChange(
    event: ChangeEvent<HTMLInputElement>,
  ) {
    const file = event.target.files?.[0];
    event.target.value = "";

    if (!file) return;

    setAttachmentError("");
    setIsUploading(true);

    try {
      const formData = new FormData();
      formData.append("file", file);

      const result = await postFileApi<Attachment>(
        "/api/v1/assistant/attachments",
        formData,
      );

      setAttachment(result);
    } catch (error) {
      setAttachmentError(
        error instanceof Error
          ? error.message
          : "Unable to upload this document.",
      );
    } finally {
      setIsUploading(false);
    }
  }

  async function sendMessage(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    const content = draft.trim();
    if ((!content && !attachment) || isSending || isUploading) return;

    const displayContent = attachment
      ? `${content || "Please analyse the attached document."}\n\nAttached file: ${attachment.filename}`
      : content;

    const baseRequest = attachment
      ? `${(content || "Please analyse the attached document.").slice(0, 3000)}\n\nAttached document: ${attachment.filename}\n\nExtracted document content:`
      : content;

    const documentLimit = attachment
      ? Math.max(0, 3900 - baseRequest.length)
      : 0;

    const documentText = attachment
      ? attachment.text.slice(0, documentLimit)
      : "";

    const requestContent = attachment
      ? `${baseRequest}\n${documentText}`
      : content;

    const id = activeId ?? crypto.randomUUID();
    const isNew = !activeId;

    const previousMessages = isNew
      ? []
      : (activeConversation?.messages ?? [])
          .slice(-12)
          .map(({ role, content }) => ({ role, content }));

    const message: Message = {
      id: crypto.randomUUID(),
      role: "user",
      content: displayContent,
    };

    setConversations((current) => {
      if (isNew) {
        return [
          {
            id,
            title: (content || attachment?.filename || "Document analysis").length > 30
              ? `${(content || attachment?.filename || "Document analysis").slice(0, 30)}...`
              : (content || attachment?.filename || "Document analysis"),
            messages: [message],
          },
          ...current,
        ];
      }

      return current.map((conversation) =>
        conversation.id === id
          ? { ...conversation, messages: [...conversation.messages, message] }
          : conversation,
      );
    });

    setActiveId(id);
    setDraft("");
    setIsSending(true);

    try {
      const result = await postApi<{
        response: string;
        model: string;
        language: string;
        charts?: ChartSpec[];
      }>("/api/v1/assistant/chat", {
        message: requestContent,
        history: previousMessages,
        language: "English",
      });

      const assistantMessage: Message = {
        id: crypto.randomUUID(),
        role: "assistant",
        content: result.response,
        charts: result.charts ?? [],
      };

      setConversations((current) =>
        current.map((conversation) =>
          conversation.id === id
            ? {
                ...conversation,
                messages: [...conversation.messages, assistantMessage],
              }
            : conversation,
        ),
      );
      setAttachment(null);
      setAttachmentError("");
    } catch (error) {
      const errorMessage: Message = {
        id: crypto.randomUUID(),
        role: "assistant",
        content:
          error instanceof Error
            ? `I couldn't process your message. ${error.message}`
            : "I couldn't connect to the AI assistant. Please try again.",
      };

      setConversations((current) =>
        current.map((conversation) =>
          conversation.id === id
            ? {
                ...conversation,
                messages: [...conversation.messages, errorMessage],
              }
            : conversation,
        ),
      );
    } finally {
      setIsSending(false);
    }
  }

  function cancelSpeechPlayback() {
    speechRequestIdRef.current += 1;

    speechAbortControllerRef.current?.abort();
    speechAbortControllerRef.current = null;

    if (pcmReaderRef.current) {
      void pcmReaderRef.current.cancel().catch(() => {});
      pcmReaderRef.current = null;
    }

    pcmSourcesRef.current.forEach((source) => {
      source.onended = null;
      try {
        source.stop();
      } catch {
        // The source may already have stopped.
      }
      source.disconnect();
    });
    pcmSourcesRef.current.clear();

    const context = audioContextRef.current;
    audioContextRef.current = null;

    if (context && context.state !== "closed") {
      void context.close().catch(() => {});
    }

    activeSpeechMessageRef.current = null;
    nextPcmStartTimeRef.current = 0;
    speechStreamFinishedRef.current = false;
  }

  async function handleSpeak(message: Message) {
    if (activeSpeechMessageRef.current === message.id) {
      cancelSpeechPlayback();
      setSpeakingMessageId(null);
      setLoadingSpeechId(null);
      return;
    }

    cancelSpeechPlayback();

    const requestId = ++speechRequestIdRef.current;
    const controller = new AbortController();

    speechAbortControllerRef.current = controller;
    activeSpeechMessageRef.current = message.id;

    setSpeakingMessageId(null);
    setLoadingSpeechId(null);
    setSpeechError(null);

    const text = prepareSpeechText(message.content);

    if (!selectedVoice) {
      activeSpeechMessageRef.current = null;
      setSpeechError({
        messageId: message.id,
        message: "Please select a voice before playing audio.",
      });
      return;
    }

    if (!text) {
      activeSpeechMessageRef.current = null;
      setSpeechError({
        messageId: message.id,
        message: "There is no text available to read aloud.",
      });
      return;
    }

    if (text.length > 2000) {
      activeSpeechMessageRef.current = null;
      setSpeechError({
        messageId: message.id,
        message: "This response exceeds the 2,000-character speech limit.",
      });
      return;
    }

    setLoadingSpeechId(message.id);

    try {
      const context = new AudioContext();
      audioContextRef.current = context;

      await context.resume();

      if (requestId !== speechRequestIdRef.current) {
        return;
      }

      const response = await postPcmStreamApi(
        "/api/v1/voices/speech/stream",
        {
          text,
          voice_id: selectedVoice,
        },
        controller.signal,
      );

      if (requestId !== speechRequestIdRef.current) {
        return;
      }

      const sampleRate = Number(
        response.headers.get("X-Sample-Rate") || "48000",
      );

      if (
        !Number.isFinite(sampleRate) ||
        sampleRate < 8000 ||
        sampleRate > 192000
      ) {
        throw new Error("The speech service returned an invalid sample rate.");
      }

      const reader = response.body!.getReader();
      pcmReaderRef.current = reader;

      let pendingByte: number | null = null;
      let receivedAudio = false;

      while (true) {
        const { value, done } = await reader.read();

        if (requestId !== speechRequestIdRef.current) {
          return;
        }

        if (done) {
          break;
        }

        if (!value || value.length === 0) {
          continue;
        }

        let bytes: Uint8Array;

        if (pendingByte !== null) {
          bytes = new Uint8Array(value.length + 1);
          bytes[0] = pendingByte;
          bytes.set(value, 1);
          pendingByte = null;
        } else {
          bytes = value;
        }

        if (bytes.length % 2 !== 0) {
          pendingByte = bytes[bytes.length - 1];
          bytes = bytes.subarray(0, bytes.length - 1);
        }

        const sampleCount = Math.floor(bytes.length / 2);

        if (sampleCount === 0) {
          continue;
        }

        const audioBuffer = context.createBuffer(
          1,
          sampleCount,
          sampleRate,
        );

        const channel = audioBuffer.getChannelData(0);
        const view = new DataView(
          bytes.buffer,
          bytes.byteOffset,
          bytes.byteLength,
        );

        for (let index = 0; index < sampleCount; index += 1) {
          channel[index] = view.getInt16(index * 2, true) / 32768;
        }

        const sourceNode = context.createBufferSource();
        sourceNode.buffer = audioBuffer;
        sourceNode.connect(context.destination);

        const startAt = Math.max(
          context.currentTime + (receivedAudio ? 0 : 0.08),
          nextPcmStartTimeRef.current,
        );

        sourceNode.onended = () => {
          pcmSourcesRef.current.delete(sourceNode);
          sourceNode.disconnect();

          if (
            requestId === speechRequestIdRef.current &&
            speechStreamFinishedRef.current &&
            pcmSourcesRef.current.size === 0
          ) {
            activeSpeechMessageRef.current = null;
            speechAbortControllerRef.current = null;
            pcmReaderRef.current = null;

            setSpeakingMessageId(null);
            setLoadingSpeechId(null);

            audioContextRef.current = null;

            if (context.state !== "closed") {
              void context.close().catch(() => {});
            }
          }
        };

        pcmSourcesRef.current.add(sourceNode);
        sourceNode.start(startAt);

        nextPcmStartTimeRef.current =
          startAt + audioBuffer.duration;

        if (!receivedAudio) {
          receivedAudio = true;
          setLoadingSpeechId(null);
          setSpeakingMessageId(message.id);
        }
      }

      if (pendingByte !== null) {
        throw new Error("The PCM stream ended with incomplete audio data.");
      }

      if (!receivedAudio) {
        throw new Error("MsingiAI returned an empty audio stream.");
      }

      speechStreamFinishedRef.current = true;

      if (requestId === speechRequestIdRef.current) {
        setLoadingSpeechId(null);
      }

      if (pcmSourcesRef.current.size === 0) {
        activeSpeechMessageRef.current = null;
        speechAbortControllerRef.current = null;
        pcmReaderRef.current = null;
        setSpeakingMessageId(null);

        audioContextRef.current = null;

        if (context.state !== "closed") {
          await context.close();
        }
      }
    } catch (error) {
      if (requestId !== speechRequestIdRef.current) {
        return;
      }

      const wasAborted =
        error instanceof Error && error.name === "AbortError";

      cancelSpeechPlayback();

      setLoadingSpeechId(null);
      setSpeakingMessageId(null);

      if (!wasAborted) {
        setSpeechError({
          messageId: message.id,
          message:
            error instanceof Error
              ? error.message
              : "Unable to generate speech. Please try again.",
        });
      }
    }
  }

  function handleToggleMic() {
    if (isListening) {
      recognitionRef.current?.stop();
      setIsListening(false);
      return;
    }

    const speechWindow = window as unknown as {
      SpeechRecognition?: new () => {
        lang: string;
        continuous: boolean;
        interimResults: boolean;
        onresult: ((event: {
          results: ArrayLike<ArrayLike<{ transcript: string }>>;
        }) => void) | null;
        onerror: ((event: { error: string }) => void) | null;
        onend: (() => void) | null;
        start: () => void;
        stop: () => void;
      };
      webkitSpeechRecognition?: new () => {
        lang: string;
        continuous: boolean;
        interimResults: boolean;
        onresult: ((event: {
          results: ArrayLike<ArrayLike<{ transcript: string }>>;
        }) => void) | null;
        onerror: ((event: { error: string }) => void) | null;
        onend: (() => void) | null;
        start: () => void;
        stop: () => void;
      };
    };

    const SpeechRecognitionCtor =
      speechWindow.SpeechRecognition || speechWindow.webkitSpeechRecognition;

    if (!SpeechRecognitionCtor) {
      setMicError(
        "Voice input is not supported in this browser. Try Chrome or Edge.",
      );
      return;
    }

    setMicError("");
    const recognition = new SpeechRecognitionCtor();
    recognition.lang = "en-KE";
    recognition.continuous = false;
    recognition.interimResults = true;

    const baseDraft = draft.trim() ? `${draft.trim()} ` : "";

    recognition.onresult = (event) => {
      let transcript = "";
      for (let i = 0; i < event.results.length; i += 1) {
        transcript += event.results[i][0]?.transcript ?? "";
      }
      setDraft(`${baseDraft}${transcript}`);
    };

    recognition.onerror = (event) => {
      setIsListening(false);
      if (event.error === "not-allowed") {
        setMicError(
          "Microphone permission denied. Allow mic access in your browser.",
        );
      } else if (event.error === "no-speech") {
        setMicError("No speech detected. Please try again.");
      } else {
        setMicError(`Voice input error: ${event.error}`);
      }
    };

    recognition.onend = () => {
      setIsListening(false);
      recognitionRef.current = null;
    };

    recognitionRef.current = recognition;
    setIsListening(true);
    recognition.start();
  }

  useEffect(() => {
    return () => {
      cancelSpeechPlayback();
      recognitionRef.current?.stop();
    };
  }, []);

  // eslint-disable-next-line @typescript-eslint/no-unused-vars
  function selectPrompt(prompt: string) {
    setDraft(prompt);
  }

  return (
    <section className={`gpt-shell ${sidebarOpen ? "" : "sidebar-collapsed"}`}>
      {sidebarOpen && (
        <aside className="gpt-sidebar">
          <div className="gpt-sidebar-top">
            <div className="gpt-brand">
              <span>Bata AI</span>
            </div>

            <button
              className="gpt-icon-button"
              onClick={() => setSidebarOpen(false)}
              title="Close sidebar"
              aria-label="Close sidebar"
            >
              <Menu size={19} />
            </button>
          </div>

          <button className="gpt-new-chat" onClick={createChat}>
            <Plus size={17} />
            <span>New chat</span>
          </button>



          <div className="gpt-history">
            {conversations.length === 0 ? null : (
              conversations.map((conversation) => (
                <div
                  key={conversation.id}
                  className={`gpt-history-item ${
                    activeId === conversation.id ? "active" : ""
                  }`}
                >
                  {renamingId === conversation.id ? (
                    <form
                      className="gpt-rename-form"
                      onSubmit={(event) => {
                        event.preventDefault();
                        saveRename(conversation.id);
                      }}
                    >
                      <input
                        autoFocus
                        value={renameValue}
                        onChange={(event) => setRenameValue(event.target.value)}
                        onKeyDown={(event) => {
                          if (event.key === "Escape") setRenamingId(null);
                        }}
                        aria-label="Rename conversation"
                      />
                      <button type="submit" aria-label="Save name">
                        <ArrowUp size={14} />
                      </button>
                    </form>
                  ) : (
                    <>
                      <button
                        className="gpt-history-select"
                        onClick={() => {
                          setActiveId(conversation.id);
                          setMenuId(null);
                        }}
                      >
                        <MessageSquare size={15} />
                        <span>{conversation.title}</span>
                      </button>

                      <div className="gpt-history-menu-wrap">
                        <button
                          className="gpt-history-menu-button"
                          onClick={() =>
                            setMenuId(
                              menuId === conversation.id ? null : conversation.id,
                            )
                          }
                          aria-label="Conversation options"
                        >
                          <MoreHorizontal size={17} />
                        </button>

                        {menuId === conversation.id && (
                          <div className="gpt-context-menu">
                            <button onClick={() => beginRename(conversation)}>
                              <Pencil size={14} />
                              Rename
                            </button>
                            <button
                              className="delete-option"
                              onClick={() => deleteChat(conversation.id)}
                            >
                              <Trash2 size={14} />
                              Delete
                            </button>
                          </div>
                        )}
                      </div>
                    </>
                  )}
                </div>
              ))
            )}
          </div>

          <div className="gpt-account">
            <div className="gpt-account-avatar">B</div>
            <div>

            </div>
          </div>
        </aside>
      )}

      <main className="gpt-main">
        <header className="gpt-topbar">
          <div className="gpt-topbar-left">
            {!sidebarOpen && (
              <button
                className="gpt-icon-button"
                onClick={() => setSidebarOpen(true)}
                aria-label="Open sidebar"
                title="Open sidebar"
              >
                <Menu size={19} />
              </button>
            )}

            <div className="gpt-model-select">
              <span>Bata Sustainability Analyst</span>
              <ChevronDown size={15} />
            </div>
          </div>

          <label className="gpt-voice">
            <select
              value={selectedVoice}
              onChange={(event) => setSelectedVoice(event.target.value)}
              aria-label="AI voice"
              disabled={voicesLoading || voices.length === 0}
              title={voiceError || "Select AI voice"}
            >
              {voicesLoading ? (
                <option value="">Loading voices...</option>
              ) : voices.length === 0 ? (
                <option value="">Voices unavailable</option>
              ) : (
                voices.map((voice) => (
                  <option key={voice.id} value={voice.id}>
                    {voice.label}
                  </option>
                ))
              )}
            </select>
          </label>
        </header>

        <div className="gpt-conversation">
          {!activeConversation || activeConversation.messages.length === 0 ? (
            <div className="gpt-welcome">

              <h1>What can I help you with?</h1>

            </div>
          ) : (
            <div className="gpt-message-list">
              {activeConversation.messages.map((message) => (
                <article
                  key={message.id}
                  className={`gpt-message ${message.role}`}
                >
                  {message.role === "assistant" ? (
                    <>

                      <div className="gpt-message-content">
                        <div className="gpt-message-body">
                          <ReactMarkdown remarkPlugins={[remarkGfm]}>
                            {message.content}
                          </ReactMarkdown>
                        </div>

                        {message.charts?.map((chart, index) => (
                          <AssistantChart
                            key={`${message.id}-chart-${index}`}
                            chart={chart}
                          />
                        ))}

                        <div className="gpt-message-actions">
                          <button
                            type="button"
                            className="gpt-read-aloud-button"
                            onClick={() => void handleSpeak(message)}
                            disabled={
                              loadingSpeechId !== null &&
                              loadingSpeechId !== message.id
                            }
                            title={
                              loadingSpeechId === message.id
                                ? "Stop speech generation"
                                : speakingMessageId === message.id
                                  ? "Stop playback"
                                  : "Read aloud using MsingiAI Voices"
                            }
                            aria-label={
                              loadingSpeechId === message.id
                                ? "Stop speech generation"
                                : speakingMessageId === message.id
                                  ? "Stop reading aloud"
                                  : "Read response aloud"
                            }
                          >
                            {loadingSpeechId === message.id ? (
                              <LoaderCircle size={17} className="gpt-speech-spinner" />
                            ) : speakingMessageId === message.id ? (
                              <Square size={15} />
                            ) : (
                              <Volume2 size={18} />
                            )}
                          </button>

                          {speechError?.messageId === message.id && (
                            <span className="gpt-speech-error">
                              {speechError.message}
                            </span>
                          )}
                        </div>
                      </div>
                    </>
                  ) : (
                    <div className="gpt-message-body">
                      {message.content}
                    </div>
                  )}
                </article>
              ))}


            </div>
          )}
        </div>

        <footer className="gpt-composer-section">
          <form className="gpt-composer" onSubmit={sendMessage}>
            <input
              id="bata-document-upload"
              type="file"
              accept=".pdf,.docx,.xlsx,.csv,.txt,.md"
              hidden
              onChange={handleAttachmentChange}
            />

            {(attachment || isUploading || attachmentError) && (
              <div className="gpt-attachment-status">
                {isUploading ? (
                  <span>Uploading and reading document...</span>
                ) : attachment ? (
                  <>
                    <span title={attachment.filename}>
                      <Paperclip size={14} />
                      {attachment.filename}
                    </span>
                    <button
                      type="button"
                      onClick={() => setAttachment(null)}
                      aria-label="Remove attachment"
                      title="Remove attachment"
                    >
                      <X size={14} />
                    </button>
                  </>
                ) : (
                  <span className="gpt-attachment-error">
                    {attachmentError}
                  </span>
                )}
              </div>
            )}

            <textarea
              value={draft}
              onChange={(event) => setDraft(event.target.value)}
              onKeyDown={(event) => {
                if (event.key === "Enter" && !event.shiftKey) {
                  event.preventDefault();
                  event.currentTarget.form?.requestSubmit();
                }
              }}
              placeholder="Message Bata Sustainability Analyst"
              rows={1}
              aria-label="Message Bata Sustainability Analyst"
            />

            <div className="gpt-composer-bottom">
              <div className="gpt-composer-actions">
                <button
                  type="button"
                  disabled={isUploading || isSending}
                  title="Attach PDF, DOCX, XLSX, CSV or text file"
                  aria-label="Attach files"
                  onClick={() =>
                    document.getElementById("bata-document-upload")?.click()
                  }
                >
                  <Paperclip size={18} />
                </button>
                <button
                  type="button"
                  disabled
                  title="Web search"
                  aria-label="Web search"
                >
                  <MoreHorizontal size={17} />
                </button>
              </div>

              <div className="gpt-send-actions">
                <button
                  type="button"
                  className="gpt-mic-button"
                  onClick={handleToggleMic}
                  disabled={isSending || isUploading}
                  title={micError || (isListening ? "Stop recording" : "Voice input")}
                  aria-label={isListening ? "Stop voice input" : "Start voice input"}
                  aria-pressed={isListening}
                >
                  {isListening ? <Square size={15} /> : <Mic size={18} />}
                </button>
                <button
                  type="submit"
                  className="gpt-send-button"
                  disabled={(!draft.trim() && !attachment) || isSending || isUploading}
                  aria-label="Send message"
                >
                  <ArrowUp size={19} />
                </button>
              </div>
            </div>
          </form>

        </footer>
      </main>
    </section>
  );
}
