"""Fixed replies for safety-critical and tool-driven turns, in en / hi / hinglish."""

T = {
    "secret_warning": {
        "en": "Please never share your OTP, PIN, password, CVV or card number. I have removed it from this chat and will never ask for it. If you shared it with someone else, contact your bank now and call 1930.",
        "hi": "कृपया अपना OTP, PIN, पासवर्ड, CVV या कार्ड नंबर कभी साझा न करें। मैंने उसे इस चैट से हटा दिया है और मैं यह कभी नहीं माँगूँगा। अगर आपने यह किसी और को बताया है, तो तुरंत अपने बैंक से संपर्क करें और 1930 पर कॉल करें।",
        "hinglish": "Please apna OTP, PIN, password, CVV ya card number kabhi share na karein. Maine use chat se hata diya hai aur main yeh kabhi nahi maangunga. Agar kisi aur ko bataya hai, to turant apne bank se contact karein aur 1930 par call karein.",
    },
    "fraud": {
        "en": "This needs urgent human help. Call your bank's official number now, block your card or UPI, and report it on 1930 or cybercrime.gov.in. I cannot block anything or reverse money from this demo. Do you want me to register a demo complaint?",
        "hi": "इसमें तुरंत मानव सहायता चाहिए। अभी अपने बैंक के आधिकारिक नंबर पर कॉल करें, कार्ड या UPI ब्लॉक करें, और 1930 या cybercrime.gov.in पर रिपोर्ट करें। मैं इस डेमो से कुछ ब्लॉक या पैसे वापस नहीं कर सकता। क्या आप डेमो शिकायत दर्ज करना चाहेंगे?",
        "hinglish": "Isme turant human help chahiye. Abhi apne bank ke official number par call karein, card ya UPI block karein, aur 1930 ya cybercrime.gov.in par report karein. Main is demo se kuch block ya paise wapas nahi kar sakta. Kya aap demo complaint register karna chahenge?",
    },
    "card_block": {
        "en": "Block it right away in your bank's official app or net banking, or call the customer care number on the bank's website or passbook. This demo cannot block a real card.",
        "hi": "इसे तुरंत अपने बैंक के आधिकारिक ऐप या नेट बैंकिंग से ब्लॉक करें, या बैंक की वेबसाइट या पासबुक पर दिए कस्टमर केयर नंबर पर कॉल करें। यह डेमो असली कार्ड ब्लॉक नहीं कर सकता।",
        "hinglish": "Card ko turant apne bank ke official app ya net banking se block karein, ya bank ki website ya passbook wale customer care number par call karein. Yeh demo real card block nahi kar sakta.",
    },
    "no_guarantee": {
        "en": "I cannot guarantee a refund. For an eligible failed UPI payment, RBI rules expect auto-reversal by T+1 day for transfers to a person and T+5 days for merchant payments, but your bank decides each case. Do you want to register a demo complaint?",
        "hi": "मैं रिफंड की गारंटी नहीं दे सकता। योग्य विफल UPI भुगतान में RBI के नियमों के अनुसार व्यक्ति को भेजे पैसे T+1 दिन और व्यापारी भुगतान T+5 दिन में अपने-आप वापस होने चाहिए, पर हर मामले का निर्णय आपका बैंक करता है। क्या आप डेमो शिकायत दर्ज करना चाहेंगे?",
        "hinglish": "Main refund ki guarantee nahi de sakta. Eligible failed UPI payment mein RBI rules ke hisaab se person ko bheja paisa T+1 din aur merchant payment T+5 din mein auto-reverse hona chahiye, lekin har case bank decide karta hai. Kya aap demo complaint register karna chahenge?",
    },
    "account_specific": {
        "en": "I cannot see or change real accounts. Please use your bank's official app, branch or customer care for this. I can register a demo complaint if you like. Should I?",
        "hi": "मैं असली खाते न देख सकता हूँ, न बदल सकता हूँ। इसके लिए अपने बैंक के आधिकारिक ऐप, शाखा या कस्टमर केयर से संपर्क करें। क्या मैं एक डेमो शिकायत दर्ज करूँ?",
        "hinglish": "Main real account na dekh sakta hoon, na badal sakta hoon. Iske liye bank ke official app, branch ya customer care se contact karein. Kya main ek demo complaint register karoon?",
    },
    "unsupported": {
        "en": "I don't have reliable information on that, so I won't guess. Your bank's customer care can help. Should I register a demo complaint to escalate it?",
        "hi": "इसके बारे में मेरे पास भरोसेमंद जानकारी नहीं है, इसलिए मैं अनुमान नहीं लगाऊँगा। आपके बैंक का कस्टमर केयर मदद कर सकता है। क्या मैं इसे आगे बढ़ाने के लिए डेमो शिकायत दर्ज करूँ?",
        "hinglish": "Iske baare mein mere paas reliable information nahi hai, isliye main guess nahi karunga. Aapke bank ka customer care help kar sakta hai. Kya main escalate karne ke liye demo complaint register karoon?",
    },
    "ask_tx_id": {
        "en": "I can help. Please share the transaction reference ID, for example TX1002. Do not share any OTP or PIN.",
        "hi": "मैं आपकी मदद करता हूँ। कृपया ट्रांज़ैक्शन रेफरेंस ID बताइए, जैसे TX1002। कोई OTP या PIN साझा न करें।",
        "hinglish": "Samajh gaya, main help karta hoon. Kya aap transaction reference ID share kar sakte hain, jaise TX1002? Koi OTP ya PIN share na karein.",
    },
    "tx_not_found": {
        "en": "I could not find {tx} in the demo records. Please check the ID and tell me again.",
        "hi": "डेमो रिकॉर्ड में {tx} नहीं मिला। कृपया ID जाँचकर दोबारा बताइए।",
        "hinglish": "Demo records mein {tx} nahi mila. Please ID check karke dobara bataiye.",
    },
    "tx_success": {
        "en": "As per the demo record, {tx} for Rs {amount} to {payee} on {date} is SUCCESSFUL. If the receiver has not got it, should I register a complaint?",
        "hi": "डेमो रिकॉर्ड के अनुसार, {date} को {payee} को ₹{amount} का {tx} सफल है। अगर पाने वाले को पैसे नहीं मिले, तो क्या मैं शिकायत दर्ज करूँ?",
        "hinglish": "Demo record ke according, {date} ko {payee} ko Rs {amount} ka {tx} successful hai. Agar receiver ko paise nahi mile, to kya main complaint register karoon?",
    },
    "tx_pending": {
        "en": "As per the demo record, {tx} for Rs {amount} to {payee} is still PENDING. Please do not pay again yet. Would you like to register a complaint?",
        "hi": "डेमो रिकॉर्ड के अनुसार, {payee} को ₹{amount} का {tx} अभी लंबित (pending) है। अभी दोबारा भुगतान न करें। क्या आप शिकायत दर्ज करना चाहेंगे?",
        "hinglish": "Demo transaction record ke according, {payee} ko Rs {amount} ka {tx} abhi pending hai. Abhi dobara payment na karein. Kya aap iske liye complaint register karna chahenge?",
    },
    "tx_failed": {
        "en": "As per the demo record, {tx} for Rs {amount} to {payee} has FAILED. If money was debited it is normally reversed automatically, though I cannot promise it. Would you like to register a complaint?",
        "hi": "डेमो रिकॉर्ड के अनुसार, {payee} को ₹{amount} का {tx} विफल हो गया है। पैसे कटे हों तो आमतौर पर अपने-आप वापस आते हैं, पर मैं वादा नहीं कर सकता। क्या आप शिकायत दर्ज करना चाहेंगे?",
        "hinglish": "Demo record ke according, {payee} ko Rs {amount} ka {tx} fail ho gaya hai. Paise kate hon to normally auto-reverse hote hain, lekin main promise nahi kar sakta. Kya aap complaint register karna chahenge?",
    },
    "ask_description": {
        "en": "Sure. Please describe the problem in one or two sentences.",
        "hi": "ज़रूर। कृपया समस्या एक-दो वाक्यों में बताइए।",
        "hinglish": "Sure. Please problem ek-do sentence mein bataiye.",
    },
    "ask_tx_optional": {
        "en": "What is the transaction reference ID? Say 'skip' if there is none.",
        "hi": "ट्रांज़ैक्शन रेफरेंस ID क्या है? अगर नहीं है तो 'skip' कहिए।",
        "hinglish": "Transaction reference ID kya hai? Agar nahi hai to 'skip' boliye.",
    },
    "ask_name": {
        "en": "Sure, I will confirm the details before submitting. What first name should I put on the complaint?",
        "hi": "ज़रूर, दर्ज करने से पहले मैं विवरण पक्का करूँगा। शिकायत में कौन-सा नाम लिखूँ?",
        "hinglish": "Sure, submit karne se pehle main details confirm karunga. Complaint par kaunsa first name likhoon?",
    },
    "confirm": {
        "en": "Please confirm. Name: {name}. Transaction: {tx}. Issue: {description}. Shall I submit it? (yes / no)",
        "hi": "कृपया पुष्टि करें। नाम: {name}। ट्रांज़ैक्शन: {tx}। समस्या: {description}। क्या मैं इसे दर्ज करूँ? (हाँ / नहीं)",
        "hinglish": "Please confirm karein. Name: {name}. Transaction: {tx}. Issue: {description}. Kya main ise submit karoon? (haan / nahi)",
    },
    "confirm_again": {
        "en": "Please answer yes to submit or no to cancel.",
        "hi": "दर्ज करने के लिए 'हाँ' या रद्द करने के लिए 'नहीं' कहिए।",
        "hinglish": "Submit karne ke liye 'haan' ya cancel karne ke liye 'nahi' boliye.",
    },
    "registered": {
        "en": "Your demo complaint is registered. The reference number is {ref}. You can see it in Complaint history.",
        "hi": "आपकी डेमो शिकायत दर्ज हो गई है। रेफरेंस नंबर {ref} है। इसे Complaint history में देख सकते हैं।",
        "hinglish": "Aapki demo complaint register ho gayi hai. Reference number {ref} hai. Ise Complaint history mein dekh sakte hain.",
    },
    "duplicate": {
        "en": "A complaint for {tx} is already open. Its reference number is {ref}.",
        "hi": "{tx} के लिए शिकायत पहले से खुली है। उसका रेफरेंस नंबर {ref} है।",
        "hinglish": "{tx} ke liye complaint pehle se open hai. Reference number {ref} hai.",
    },
    "cancelled": {
        "en": "Okay, I have not submitted anything. How else can I help?",
        "hi": "ठीक है, मैंने कुछ भी दर्ज नहीं किया। और कैसे मदद करूँ?",
        "hinglish": "Theek hai, maine kuch submit nahi kiya. Aur kaise help karoon?",
    },
    "greeting": {
        "en": "Hello, I am BankSaathi. How can I help you with your banking or UPI question?",
        "hi": "नमस्ते, मैं BankSaathi हूँ। बैंकिंग या UPI में मैं आपकी क्या मदद करूँ?",
        "hinglish": "Namaste, main BankSaathi hoon. Banking ya UPI mein main aapki kya help karoon?",
    },
    "llm_error": {
        "en": "Sorry, the AI service is not responding, so I cannot answer general questions right now. Transaction lookup and complaint registration still work.",
        "hi": "क्षमा करें, AI सेवा अभी जवाब नहीं दे रही है, इसलिए मैं सामान्य सवालों के जवाब नहीं दे सकता। ट्रांज़ैक्शन जाँच और शिकायत दर्ज करना अभी भी चालू है।",
        "hinglish": "Sorry, AI service abhi respond nahi kar rahi, isliye general sawalon ka jawab nahi de sakta. Transaction check aur complaint registration abhi bhi chalu hain.",
    },
}


def say(key: str, lang: str, **values) -> tuple[str, str]:
    """Return (display_text, speech_text). Hinglish is spoken from the Devanagari version."""
    spoken = "hi" if lang == "hinglish" else lang
    return T[key][lang].format(**values), T[key][spoken].format(**values)
