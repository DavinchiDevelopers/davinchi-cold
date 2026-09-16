/**
 * Davinchi Cold — AI Receptionist
 * Voximplant VoxEngine scenario
 */

require("Modules/ASR");

const BACKEND_URL    = "http://217.60.249.102:8001/api/receptionist";
const SILENCE_MS     = 8000;
const MAX_TURNS      = 12;

let call, asr;
let history      = [];
let leadId       = 0;
let callerPhone  = "";
let transcript   = [];
let turnCount    = 0;
let callStart    = Date.now();

// ─── TTS ─────────────────────────────────────────────────────────────────────

function speak(text, onDone) {
    Logger.write("BOT: " + text);
    const player = VoxEngine.createTTSPlayer(text, {
        lang:  "ru-RU",
        voice: "alena",
        rate:  "medium",
    });
    player.addEventHandler(PlayerEvents.PlaybackFinished, onDone);
    player.play(call);
}

// ─── ASR ─────────────────────────────────────────────────────────────────────

function listen() {
    asr = VoxEngine.createASR({
        lang:             "ru-RU",
        singleUtterance:  true,
        interimResultsTimeout: SILENCE_MS,
    });
    call.sendMediaTo(asr);

    asr.addEventHandler(ASREvents.Result, function(e) {
        const text = (e.text || "").trim();
        Logger.write("USER: " + text);
        if (!text) { listen(); return; }
        processUserInput(text);
    });

    asr.addEventHandler(ASREvents.Error, function() {
        speak("Извините, не расслышал. Повторите, пожалуйста.", listen);
    });
}

// ─── conversation ─────────────────────────────────────────────────────────────

function processUserInput(text) {
    transcript.push("Клиент: " + text);
    history.push({ role: "user", text: text });
    turnCount++;

    if (turnCount > MAX_TURNS) {
        endCall("Спасибо за звонок! До свидания.");
        return;
    }

    const payload = JSON.stringify({
        lead_id:      leadId,
        caller_phone: callerPhone,
        history:      history.slice(0, -1),
        user_text:    text,
    });

    Net.httpRequest(BACKEND_URL + "/chat", {
        method:  "POST",
        headers: { "Content-Type": "application/json" },
        body:    payload,
        callback: function(code, body) {
            if (code !== 200) {
                speak("Извините, технический сбой. Перезвоните позже.", function() { endCall(""); });
                return;
            }
            var data;
            try { data = JSON.parse(body); } catch(e) {
                speak("Технический сбой. Перезвоните позже.", function() { endCall(""); });
                return;
            }

            var reply = data.reply || "";
            history.push({ role: "assistant", text: reply });
            transcript.push("Бот: " + reply);

            if (data.end_call) {
                saveLog(data.appointment);
                speak(reply, function() { endCall(""); });
            } else {
                speak(reply, listen);
            }
        }
    });
}

// ─── lookup lead by called number ────────────────────────────────────────────

function lookupLead(calledNumber, onDone) {
    Net.httpRequest(BACKEND_URL + "/lookup?phone=" + encodeURIComponent(calledNumber), {
        method: "GET",
        callback: function(code, body) {
            if (code === 200) {
                try {
                    var data = JSON.parse(body);
                    if (data.lead_id) { leadId = data.lead_id; }
                } catch(e) {}
            }
            onDone();
        }
    });
}

// ─── save log ─────────────────────────────────────────────────────────────────

function saveLog(appt) {
    var body = JSON.stringify({
        lead_id:           leadId,
        caller_phone:      callerPhone,
        duration_sec:      Math.round((Date.now() - callStart) / 1000),
        transcript:        transcript.join("\n"),
        summary:           appt ? ("Запись: " + appt.name + ", " + appt.phone + ", " + appt.time) : "",
        appointment_name:  appt ? (appt.name  || "") : "",
        appointment_phone: appt ? (appt.phone || "") : "",
        appointment_time:  appt ? (appt.time  || "") : "",
        status:            "completed",
    });
    Net.httpRequest(BACKEND_URL + "/call-log", {
        method:  "POST",
        headers: { "Content-Type": "application/json" },
        body:    body,
    });
}

function endCall(goodbye) {
    var finish = function() {
        saveLog(null);
        call.hangup();
    };
    if (goodbye) {
        speak(goodbye, finish);
    } else {
        finish();
    }
}

// ─── entry point ──────────────────────────────────────────────────────────────

VoxEngine.addEventListener(AppEvents.CallAlerting, function(e) {
    call        = e.call;
    callerPhone = call.callerID() || "";
    var calledNumber = call.number() || "";

    call.addEventListener(CallEvents.Connected, function() {
        lookupLead(calledNumber, function() {
            speak(
                "Здравствуйте! Вы позвонили в нашу компанию. " +
                "Сейчас нерабочее время, но я — AI-ассистент и готов помочь. " +
                "Задайте ваш вопрос или скажите, что хотите записаться.",
                listen
            );
        });
    });

    call.addEventListener(CallEvents.Disconnected, function() {
        VoxEngine.terminate();
    });

    call.answer();
});
