import { useEffect, useRef, useState } from "react";
import "./App.css";
import logo from "./assets/logo.svg";

const API_URL = import.meta.env.VITE_API_URL ?? "";  //|| "http://localhost:8000";
const SUGGESTIONS = ["What services do you offer?", "What are your opening hours?"];

const GREETING = {
  role: "assistant",
  text: "Hello! Welcome to Bright Smile. I'm your virtual receptionist. How can I help you today?",
};

const EMPTY_BOOKING = {
  service: "",
  date: "",
  slot: null,
  name: "",
  phone: "",
  email: "",
  notes: "",
};

function Sparkle({ className }) {
  return (
    <svg className={className} viewBox="0 0 24 24" aria-hidden="true">
      <path d="M12 1.5l2.6 7.9L22.5 12l-7.9 2.6L12 22.5l-2.6-7.9L1.5 12l7.9-2.6z" />
    </svg>
  );
}

function getRoute() {
  return window.location.hash === "#/assistant" ? "assistant" : "home";
}

function formatTime(t) {
    const [h, m] = t.split(":").map(Number);
    return new Date(2000, 0, 1, h, m).toLocaleTimeString(undefined, {
      hour: "numeric",
      minute: "2-digit",
    });
  }

async function sendMessage(message) {
  let res;
  try {
    res = await fetch(`${API_URL}/api/bright-smile-concierge`, {
      method: "POST",
      credentials: "include", // send and receive the session cookie
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message }),
    });
  } catch {
    throw new Error("Can't reach the assistant right now. Please try again or call the clinic.");
  }
  if (res.status === 429) throw new Error("You're sending messages too quickly. Please wait a moment.");
  if (!res.ok) throw new Error("The assistant is unavailable. Please try again or call the clinic.");
  const data = await res.json();
  return data.content;
}

function App() {
  const [route, setRoute] = useState(getRoute);
  const [messages, setMessages] = useState([GREETING]);
  const [bookingOpen, setBookingOpen] = useState(false);
  const [booking, setBooking] = useState(EMPTY_BOOKING);
  const [submitting, setSubmitting] = useState(false);
  const [apiStatus, setApiStatus] = useState("");
  const [services, setServices] = useState([]);
  const [servicesStatus, setServicesStatus] = useState("loading"); // loading | ready | error
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    const controller = new AbortController();

    fetch(`${API_URL}/api/services`, { signal: controller.signal })
      .then((res) => {
        if (!res.ok) throw new Error();
        return res.json();
      })
      .then((data) => {
        setServices(Array.isArray(data.services) ? data.services : []);
        setServicesStatus("ready");
      })
      .catch((err) => {
        if (err.name !== "AbortError") setServicesStatus("error");
      });

    return () => controller.abort();
  }, []);

  useEffect(() => {
    const onHash = () => setRoute(getRoute());
    window.addEventListener("hashchange", onHash);
    return () => window.removeEventListener("hashchange", onHash);
  }, []);

  function go(page) {
    window.location.hash = page === "assistant" ? "#/assistant" : "#/";
  }

  async function send(text) {
    const clean = text.trim();
    if (!clean || loading) return;

    setMessages((m) => [...m, { role: "user", text: clean }]);
    setLoading(true);
    try {
      const reply = await sendMessage(clean);
      setMessages((m) => [...m, { role: "assistant", text: reply }]);
    } catch (err) {
      setMessages((m) => [...m, { role: "assistant", text: err.message }]);
    } finally {
      setLoading(false);
    }
  }

  function startBooking() {
    if (!bookingOpen) {
      setBookingOpen(true);
      setMessages((m) => [
        ...m,
        {
          role: "assistant",
          text: "Happy to help. Choose a service, a day and a time, and I'll prepare your request.",
        },
      ]);
    }
    go("assistant");
  }

  async function submitBooking() {
    if (submitting) return;
    const { service, date, slot, name, phone, email, notes } = booking;
    if (!service || !date || !slot) return;

    // 1. Build exactly what the API expects
    const payload = {
      name: name.trim(),
      email: email.trim() || null,
      phone: phone.trim(),
      date,                  // "2026-12-07"
      time: slot.time,       // "13:30"
      slot_id: slot.id,
      session_type: service,
      notes: notes.trim(),
    };

    setSubmitting(true);
    try {
      // 2. Send it as JSON
      const res = await fetch(`${API_URL}/api/book-appointment`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });

      // 3. React to the result
      if (res.status === 409) {
        setMessages((m) => [
          ...m,
          { role: "assistant", text: "Sorry, that time was just taken. Please pick another one." },
        ]);
        setBooking({ ...booking, slot: null });
        return;
      }
      if (!res.ok) throw new Error();

      const data = await res.json();
      const nice = new Date(`${date}T00:00`).toLocaleDateString(undefined, {
        weekday: "long",
        day: "numeric",
        month: "long",
      });
      setMessages((m) => [
        ...m,
        {
          role: "assistant",
          text: `Your appointment is booked: ${service}, ${nice}, at ${formatTime(slot.time)}.${
            data.code ? ` Your booking code is ${data.code}.` : ""
          }`,
        },
      ]);
      setBookingOpen(false);
      setBooking(EMPTY_BOOKING);
    } catch {
      setMessages((m) => [
        ...m,
        { role: "assistant", text: "Sorry, something went wrong. Please try again." },
      ]);
    } finally {
      setSubmitting(false);
    }
  }

  async function testConnection() {
    setApiStatus("Checking...");
    try {
      const res = await fetch(`${API_URL}/health`);
      if (!res.ok) throw new Error();
      setApiStatus("Connected");
    } catch {
      setApiStatus("Connection unavailable");
    }
  }

  return (
    <div className={`app ${route}`}>
      <header className="navbar">
        <a href="#/" className="brand" aria-label="Bright Smile Dental Center home">
          <img src={logo} alt="Bright Smile Dental Center" />
        </a>
        <nav className="nav-links">
          <a href="#/" className={route === "home" ? "active" : ""}>Home</a>
          <a href="#/assistant" className={route === "assistant" ? "active" : ""}>Assistant</a>
        </nav>
      </header>

      {route === "home" ? (
        <Home
          onAsk={(t) => {
            send(t);
            go("assistant");
          }}
          onBook={startBooking}
          onOpen={() => go("assistant")}
        />
      ) : (
        <Assistant
          messages={messages}
          send={send}
          services={services}
          servicesStatus={servicesStatus}
          bookingOpen={bookingOpen}
          setBookingOpen={setBookingOpen}
          startBooking={startBooking}
          booking={booking}
          setBooking={setBooking}
          submitBooking={submitBooking}
          submitting={submitting}
          loading={loading}
        />
      )}

      <footer className="page-footer">
        <span>© Bright Smile Dental Center</span>
        {import.meta.env.DEV && (
          <>
            <button className="connection-check" onClick={testConnection}>
              System check
            </button>
            {apiStatus && <span>{apiStatus}</span>}
          </>
        )}
      </footer>
    </div>
  );
}

function Home({ onAsk, onBook, onOpen }) {
  const [text, setText] = useState("");

  function submit(e) {
    e.preventDefault();
    if (text.trim()) onAsk(text);
  }

  return (
    <section className="hero">
      <h1>Book a visit or ask us anything.</h1>
      <p className="hero-description">
        Our virtual receptionist answers questions and prepares your
        appointment request, any time of day.
      </p>

      <div className="hero-actions">
        <button className="primary-button" onClick={onBook}>
          Book an appointment
        </button>
        <button className="text-button" onClick={onOpen}>
          Open the assistant
        </button>
      </div>

      <div className="try-box">
        <form className="try-form" onSubmit={submit}>
          <Sparkle className="try-icon" />
          <input
            type="text"
            value={text}
            maxLength={1000}
            onChange={(e) => setText(e.target.value)}
            placeholder="Try it: ask the receptionist a question"
            aria-label="Ask the receptionist"
          />
          <button type="submit" disabled={!text.trim()} aria-label="Send">
            Ask
          </button>
        </form>
        <div className="chips">
          {SUGGESTIONS.map((s) => (
            <button key={s} className="chip" onClick={() => onAsk(s)}>
              {s}
            </button>
          ))}
        </div>
      </div>
    </section>
  );
}

function Assistant({
  messages,
  send,
  services,
  servicesStatus,
  bookingOpen,
  setBookingOpen,
  startBooking,
  booking,
  setBooking,
  submitBooking,
  submitting,
  loading
}) {
  const [text, setText] = useState("");
  const endRef = useRef(null);
  const [slots, setSlots] = useState([]);
  const [slotsStatus, setSlotsStatus] = useState("idle"); // idle | loading | ready | error


  useEffect(() => {
    endRef.current?.scrollIntoView({ block: "end" });
  }, [messages, bookingOpen, loading]);

  useEffect(() => {
    if (!booking.date) {
      setSlots([]);
      setSlotsStatus("idle");
      return;
    }
    const controller = new AbortController();
    setSlotsStatus("loading");
    setSlots([]);

    fetch(`${API_URL}/api/available-slots?day=${booking.date}`, { signal: controller.signal })
      .then((res) => {
        if (!res.ok) throw new Error();
        return res.json();
      })
      .then((data) => {
        setSlots(data.slots);
        setSlotsStatus("ready");
      })
      .catch((err) => {
        if (err.name !== "AbortError") setSlotsStatus("error");
      });

    return () => controller.abort();
  }, [booking.date]);



  function submit(e) {
    e.preventDefault();
    send(text);
    setText("");
  }

  const update = (field, value) => setBooking({ ...booking, [field]: value });

  const email = booking.email.trim();
  const emailOk = email === "" || /^\S+@\S+\.\S+$/.test(email);
  const ready =
    booking.service &&
    booking.date &&
    booking.slot &&
    booking.name.trim() &&
    booking.phone.trim().length >= 7 &&
    emailOk;
  const today = new Date(Date.now() - new Date().getTimezoneOffset() * 60000)
    .toISOString()
    .split("T")[0];

  const placeholder = {
    idle: "Pick a date first",
    loading: "Loading times...",
    error: "Couldn't load times",
    ready: slots.length ? "Select a time" : "No times available",
  }[slotsStatus];


  return (
    <section className="assistant-page">
      <div className="assistant-card">
        <div className="assistant-header">
          <div className="assistant-avatar">
            <Sparkle />
          </div>
          <div className="assistant-title">
            <strong>Bright Smile Assistant</strong>
            <span>Virtual receptionist</span>
          </div>
          <span className="online-indicator">
            <span className="status-dot" /> Online
          </span>
        </div>

        <div className="chat-body" role="log" aria-live="polite">
          {messages.map((m, i) => (
            <div key={i} className={`message-row ${m.role}`}>
              {m.role === "assistant" && (
                <div className="message-avatar">
                  <Sparkle />
                </div>
              )}
              <div className="message-bubble">{m.text}</div>
            </div>
          ))}

          {loading && (
            <div className="message-row assistant">
              <div className="message-avatar"><Sparkle /></div>
              <div className="message-bubble">Typing…</div>
            </div>
          )}

          {bookingOpen ? (
            <div className="booking-form">
              <div className="field-label">Service</div>
                <div className="chips">
                  {servicesStatus === "loading" && (
                    <span className="form-hint">Loading services...</span>
                  )}
                  {servicesStatus === "error" && (
                    <span className="form-hint">Couldn't load services. Please try again later.</span>
                  )}
                  {services.map((s) => (
                    <button
                      key={s.name_en}
                      type="button"
                      className={`chip ${booking.service === s.name_en ? "selected" : ""}`}
                      onClick={() => setBooking({ ...booking, service: s.name_en })}
                    >
                      {s.name_en}
                    </button>
                  ))}
                </div>

              

              <div className="booking-row">
                <label>
                  <span className="field-label">Date</span>
                  <input
                    type="date"
                    min={today}
                    value={booking.date}
                    onChange={(e) => setBooking({ ...booking, date: e.target.value, slot: null })}
                  />
                </label>
                <label>
                  <span className="field-label">Time</span>
                  <select
                    value={booking.slot ? String(booking.slot.id) : ""}
                    disabled={slotsStatus !== "ready" || slots.length === 0}
                    onChange={(e) =>
                      setBooking({
                        ...booking,
                        slot: slots.find((s) => String(s.id) === e.target.value) || null,
                      })
                    }
                  >
                    <option value="">{placeholder}</option>
                    {slots.map((s) => (
                      <option key={s.id} value={s.id}>
                        {formatTime(s.time)}
                      </option>
                    ))}
                  </select>
                </label>
              </div>

              <div className="booking-row">
                <label>
                  <span className="field-label">Full name</span>
                  <input
                    type="text"
                    autoComplete="name"
                    value={booking.name}
                    onChange={(e) => update("name", e.target.value)}
                  />
                </label>
                <label>
                  <span className="field-label">Phone</span>
                  <input
                    type="tel"
                    autoComplete="tel"
                    value={booking.phone}
                    onChange={(e) => update("phone", e.target.value)}
                  />
                </label>
              </div>

              <label>
                <span className="field-label">Email (Optional)</span>
                <input
                  type="email"
                  autoComplete="email"
                  value={booking.email}
                  onChange={(e) => update("email", e.target.value)}
                />
                {!emailOk && (
                  <span className="form-hint">Please enter a valid email or leave it empty.</span>
                )}
              </label>

              <label>
                <span className="field-label">Notes (optional)</span>
                <textarea
                  rows={3}
                  value={booking.notes}
                  onChange={(e) => update("notes", e.target.value)}
                />
              </label>

              <div className="booking-actions">
                <button className="booking-submit" disabled={!ready || submitting} onClick={submitBooking}>
                  {submitting ? "Sending..." : "Request appointment"}
                </button>
                <button className="cancel-booking" onClick={() => setBookingOpen(false)}>
                  Cancel
                </button>
              </div>
            </div>
          ) : (
            <div className="chips quick-actions">
              <button className="chip gold" onClick={startBooking}>
                Book an appointment
              </button>
              {SUGGESTIONS.map((s) => (
                <button key={s} className="chip" onClick={() => send(s)}>
                  {s}
                </button>
              ))}
            </div>
          )}
          <div ref={endRef} />
        </div>

        <form className="chat-input" onSubmit={submit}>
          <input
            type="text"
            placeholder="Type your message"
            maxLength={1000}
            value={text}
            onChange={(e) => setText(e.target.value)}
            aria-label="Message the receptionist"
          />
          <button type="submit" disabled={!text.trim() || loading}>
            Send
          </button>
        </form>
      </div>
    </section>
  );
}

export default App;
