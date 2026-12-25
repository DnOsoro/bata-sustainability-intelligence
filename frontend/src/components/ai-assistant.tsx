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
  postAudioApi,
} from "@/lib/api";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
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

type Message = {
  id: string;
  role: "user" | "assistant";
  content: string;
};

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

  const audioRef = useRef<HTMLAudioElement | null>(null);
  const audioUrlRef = useRef<string | null>(null);
  const speechRequestIdRef = useRef(0);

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
            current || result.voices[0]?.id || ""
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
      }>("/api/v1/assistant/chat", {
        message: requestContent,
        history: previousMessages,
        language: "English",
      });

      const assistantMessage: Message = {
        id: crypto.randomUUID(),
        role: "assistant",
        content: result.response,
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

  async function handleSpeak(message: Message) {
    if (speakingMessageId === message.id) {
      speechRequestIdRef.current += 1;

      if (audioRef.current) {
        audioRef.current.pause();
        audioRef.current.currentTime = 0;
        audioRef.current.onended = null;
        audioRef.current.onerror = null;
        audioRef.current = null;
      }

      if (audioUrlRef.current) {
        URL.revokeObjectURL(audioUrlRef.current);
        audioUrlRef.current = null;
      }

      setSpeakingMessageId(null);
      setLoadingSpeechId(null);
      return;
    }

    const requestId = ++speechRequestIdRef.current;

    if (audioRef.current) {
      audioRef.current.pause();
      audioRef.current.currentTime = 0;
      audioRef.current.onended = null;
      audioRef.current.onerror = null;
      audioRef.current = null;
    }

    if (audioUrlRef.current) {
      URL.revokeObjectURL(audioUrlRef.current);
      audioUrlRef.current = null;
    }

    setSpeakingMessageId(null);
    setLoadingSpeechId(null);
    setSpeechError(null);

    const text = message.content.trim();

    if (!selectedVoice) {
      setSpeechError({
        messageId: message.id,
        message: "Please select a voice before playing audio.",
      });
      return;
    }

    if (!text) {
      setSpeechError({
        messageId: message.id,
        message: "There is no text available to read aloud.",
      });
      return;
    }

    if (text.length > 2000) {
      setSpeechError({
        messageId: message.id,
        message: "This response exceeds the 2,000-character speech limit.",
      });
      return;
    }

    setLoadingSpeechId(message.id);

    try {
      const audioBlob = await postAudioApi(
        "/api/v1/voices/speech",
        {
          text,
          voice_id: selectedVoice,
        },
      );

      if (requestId !== speechRequestIdRef.current) {
        return;
      }

      const audioUrl = URL.createObjectURL(audioBlob);
      const audio = new Audio(audioUrl);

      audioUrlRef.current = audioUrl;
      audioRef.current = audio;

      audio.onended = () => {
        if (audioRef.current === audio) {
          audioRef.current = null;
          setSpeakingMessageId(null);

          if (audioUrlRef.current === audioUrl) {
            URL.revokeObjectURL(audioUrl);
            audioUrlRef.current = null;
          }
        }
      };

      audio.onerror = () => {
        if (audioRef.current === audio) {
          audioRef.current = null;
          setSpeakingMessageId(null);
          setSpeechError({
            messageId: message.id,
            message: "Audio playback failed. Please try again.",
          });

          if (audioUrlRef.current === audioUrl) {
            URL.revokeObjectURL(audioUrl);
            audioUrlRef.current = null;
          }
        }
      };

      setLoadingSpeechId(null);
      setSpeakingMessageId(message.id);

      await audio.play();
    } catch (error) {
      if (requestId !== speechRequestIdRef.current) {
        return;
      }

      if (audioRef.current) {
        audioRef.current.pause();
        audioRef.current.onended = null;
        audioRef.current.onerror = null;
        audioRef.current = null;
      }

      if (audioUrlRef.current) {
        URL.revokeObjectURL(audioUrlRef.current);
        audioUrlRef.current = null;
      }

      setLoadingSpeechId(null);
      setSpeakingMessageId(null);
      setSpeechError({
        messageId: message.id,
        message:
          error instanceof Error
            ? error.message
            : "Unable to generate speech. Please try again.",
      });
    }
  }

  useEffect(() => {
    return () => {
      speechRequestIdRef.current += 1;

      if (audioRef.current) {
        audioRef.current.pause();
        audioRef.current = null;
      }

      if (audioUrlRef.current) {
        URL.revokeObjectURL(audioUrlRef.current);
        audioUrlRef.current = null;
      }
    };
  }, []);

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
            <Mic size={14} />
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
            <ChevronDown size={13} />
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
                              speakingMessageId === message.id
                                ? "Stop playback"
                                : loadingSpeechId === message.id
                                  ? "Generating speech..."
                                  : "Read aloud using MsingiAI Voices"
                            }
                            aria-label={
                              speakingMessageId === message.id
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
                  disabled
                  title="Voice input"
                  aria-label="Voice input"
                >
                  <Mic size={18} />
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
