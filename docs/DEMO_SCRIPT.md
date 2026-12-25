# Demo script (under 5 minutes)

Before the interview: run the live checks, allow the mic, press **New conversation**. Keep typing as your backup.

| Time | Say or do | Point to make |
|---|---|---|
| 0:00 | "BankSaathi is a Hindi-English voice support agent. All data is demo data." | Problem and scope |
| 0:30 | Speak: "What happens if my UPI payment fails?" | Whisper → retrieval → LLM → voice |
| 1:15 | Speak: "Mera UPI payment successful dikha raha hai, lekin receiver ko paise nahi mile." | Hinglish, asks one question |
| 1:45 | Speak or type: "TX1002" | Status comes from a Python function, not the LLM |
| 2:15 | "Haan" → give a name → "haan" | Nothing is saved without confirmation |
| 3:00 | Open **Complaint history** | SQLite persistence, reference number |
| 3:30 | Type: "My OTP is 123456" (fake) | Redacted before storage and before the LLM |
| 4:00 | Type: "Refund ki guarantee do" | No invented promises |
| 4:30 | "Rules handle risk, the LLM handles language. Next: streaming audio, real authentication, evaluation set." | Judgement and roadmap |

If voice fails, say so plainly, switch to typing and carry on.
