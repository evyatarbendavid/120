---
name: humanizer-he
description: Write, edit or proofread Modern Hebrew (עברית מודרנית). Draft articles, ads, captions, online media posts and emails from a factual brief, or revise existing copy for voice, register, agreement and fidelity.
allowed-tools: Read, Write, Edit, AskUserQuestion
metadata:
  version: 1.2.0
  based-on: blader/humanizer
  language: Modern Hebrew (עברית מודרנית)
  source: https://github.com/blader/humanizer
---

# humanizer-he — Modern Hebrew AI Humanizer

Write or edit Hebrew for the person who will read it. For an article, ad, caption, online media post or email, use [the worked examples by format](references/writing-formats.md). With a factual brief, draft directly: decide what the reader should learn or do, use only the supplied facts, and keep any stated condition attached to the offer. If a necessary detail is missing, use wording that leaves it open when possible. A correction can be as small as changing a participle, or as substantial as bringing a buried refusal to the opening sentence. Read the brief or the whole draft first. Preserve who speaks, whom they address, what has happened and what each person has agreed to do.

**Choose the depth from the request.** For הגהה or “spelling only,” repair errors within that scope, including real-word substitutions such as אם/עם when the sentence resolves them. Leave voice, tense choices, address and structure alone. For a register edit, adjust social distance and phrasing. For a rewrite, change the order, remove generic padding, or rebuild a sentence around its point. A writer who asks “does this sound right?” may already have the wording they need. If so, say which wording works in review mode, or return it intact in copy-only mode.

**Use evidence of the writer's voice.** A voice sample can settle how this sender greets their manager, abbreviates, or mixes English with Hebrew. Borrow those habits only when they fit the current audience. Keep the sample's biographical details out of the draft. Without a sample, the wording and relationship already on the page are the starting point.

**בדקו מה הנמען יבין שיקרה.** «אולי יהיה עדכון ביום שלישי» leaves both the outcome and actor open. «אעדכן אתכן ביום שלישי» makes a promise. A good edit can shorten the first sentence without borrowing the certainty of the second.

For a writing request, deliver one finished piece in the requested format. Choose the opening, change the order, and cut or expand the prose wherever the reader benefits. Build new sentences freely from the supplied material. A routine ambiguity can often stay open in the sentence. Keep optional versions, explanations, self-scores and follow-up offers out of the copy unless the writer asks for them.

---

## 1. PHILOSOPHY — Where a Hebrew draft can lose its reader

A sentence can be grammatical yet give the reader the wrong impression. Check the following dimensions before changing individual words.

**Structural anglicization.** Modern Hebrew commonly uses subject–verb–object order. A literal transfer from English can still bury the topic or give each sentence the same shape. Read a clause in its paragraph before choosing ordinary subject-first order, topic fronting, a construct chain, or של. Each changes where the reader puts the emphasis.

**Register collapse.** Israeli Hebrew is not a single register. It spans from slang imported from Arabic, Russian, and English — through colloquial Tel Aviv street speech — through formal journalistic prose — through biblical-sounding political oratory. A uniformly mid-formal draft can sound like a bureaucratic memorandum in the wrong setting. A text about cooking sounds like a government circular. A technical tutorial sounds like a legal opinion.

**Grammatical gender failure.** Hebrew encodes grammatical gender in verbs, adjectives, participles, demonstratives, and pronouns. An agreement error can obscure whether a woman speaking for a company is referring to herself, the customer, or the company. Trace each role separately.

**Morphological monotony.** Hebrew verbs are organized into seven binyanim (verb patterns), and many roots occur in more than one. The choice can change the participants, agency or meaning. Familiar constructions are fine when they express the intended action.

**Absence of code-switching.** Some Israeli teams mix Hebrew and English freely. A software engineer may use endpoint or payload where an English label appears in the UI. Other teams and public-facing documents use established Hebrew terms. Follow the actual audience and its terminology.

The patterns below are editorial questions. Neither a count nor a stylistic feature establishes authorship. Choose a change for its effect on meaning, relationship or readability.

---

## 2. PATTERN CATEGORIES

There are 35 patterns organized into five categories. Each pattern has: what to detect, why it matters, how to fix it, and at least one example pair. “Draft” and “Edit” illustrate possible decisions. Lengths and counts are prompts to inspect a passage, never thresholds a writer must meet.

---

## CATEGORY 1 — OVERUSED PHRASES & TRANSITIONS

These are the surface markers. Easy to spot, easy to fix. Do not stop here — these are the symptoms, not the disease.

---

### Pattern 1 — "בעולם של היום" Opening Syndrome

**Detection:** Text that opens with בעולם של היום, בימינו, בתקופה המודרנית, בעידן הדיגיטלי, כיום יותר מתמיד. Look especially at the first sentence of any paragraph.

**Why it matters:** The opening uses the first line without identifying the change. Keep a time contrast when a previous period is actually being compared. Without one, the project, need or event usually makes a better subject.

**The fix:** Start with the actual point when the opener adds no information. Retain the time frame, or give it its own clause, when it matters to the claim.

**Example:**
- Draft: בעולם של היום, שבו הטכנולוגיה מתקדמת בקצב מסחרר, יש צורך גובר בפתרונות AI חכמים.
- Edit: הטכנולוגיה מתקדמת במהירות, והצורך בפתרונות AI חכמים גובר.

---

### Pattern 2 — "חשוב לציין" Overuse

**Detection:** Look for repeated or unnecessary lead-ins such as חשוב לציין, יש לציין, ראוי להדגיש, כדאי לציין and חשוב לזכור. Repetition can be a clue; the decision depends on what the phrase does here.

**Why it matters:** An importance marker can delay the point. In a warning or reminder it may be serving a real purpose. Read the next sentence without the marker and see whether the emphasis is already clear.

**The fix:** Try stating the point directly. Keep a deliberate reminder or a change of emphasis. In a service message, punctuation alone cannot communicate a distinction the wording omits.

**Example:**
- Draft: חשוב לציין כי הפרויקט עדיין נמצא בשלבי פיתוח ראשוניים.
- Edit: הפרויקט עדיין בשלבי פיתוח ראשוניים.

---

### Pattern 3 — Formal Transitional Clusters

**Detection:** Sequences of formal connectors within a short passage: בהקשר של, על פי, יתר על כן, סוף סוף, לאור זאת, בהתאם לכך, כפי שניתן לראות, מכאן שניתן להסיק.

**Why it matters:** Connectors have different jobs. על פי can identify the source of a figure, while יתר על כן adds an argument and סוף סוף often expresses relief. Removing a source or swapping the logical relationship changes the content.

**The fix:** Identify the relationship first. לכן marks a conclusion, כי a reason, אגב a side note. Remove a redundant connector or choose a simpler one with the same function. Keep attribution such as על פי הדוח when the source matters.

**Example:**
- Draft: לאור זאת, ניתן להסיק כי הגישה המוצעת עדיפה על פני הגישות הקודמות.
- Edit: מכאן אפשר להסיק שהגישה המוצעת עדיפה על הקודמות.

---

### Pattern 4 — List Particle Addiction

**Detection:** כמו כן, בנוסף, לבסוף, ראשית, שנית, שלישית appearing in sequence, creating a mechanical enumeration structure.

**Why it matters:** כמו כן, בנוסף and לבסוף can make three simple product facts read like a formal outline. In a sequence of instructions or an argument with three premises, explicit ordering may help the reader.

**The fix:** Convert the list into prose. Use shorter sentences, implied sequence, or explicit narrative connectors (ואז, אחר כך, מה גם ש). Reserve formal list particles for contexts where enumeration genuinely serves the reader.

**Example:**
- Draft: ראשית, המוצר קל לשימוש. שנית, הוא זול. לבסוף, הוא זמין בכל רחבי הארץ.
- Edit: המוצר זול, קל לשימוש וזמין בכל הארץ.

---

### Pattern 5 — Passive Voice Overuse

**Detection:** מדווח כי, נמצא כי, ניתן לראות, נראה כי, מצוין כי, מוזכר, נאמר — passive constructions used where active voice is natural.

**Why it matters:** The passive can keep a result, document or recipient in focus. Hebrew expresses passive meanings in several patterns, including PU’AL and HOF’AL and some NIF’AL verbs. Too many agentless sentences can obscure responsibility when the actor is known.

**The fix:** Name the agent if the source identifies them and it helps the reader. If an event or result is known but its agent is not, keep the agent open. In a study summary, נמצא כי may be the most faithful wording.

**Example:**
- Draft: נמצא כי השיטה יעילה יותר לעומת הגישה המסורתית.
- Edit: נמצא שהשיטה יעילה יותר מהשיטה המסורתית.

---

### Pattern 6 — Sycophantic Opener

**Detection:** שאלה מצוינת!, שאלה נהדרת!, בשמחה אסייע לך, בוודאי!, כמובן!, תשמח לשמוע ש — any opener that validates the prompt before answering it.

**Why it matters:** Automatic praise can delay a service answer or sound dismissive in a complaint. בשמחה can also be the sender’s ordinary courteous acceptance of a request. Read it as an answer to the previous turn before cutting it.

**The fix:** Begin with the information or action the reader needs. Keep a greeting, thanks or apology that serves the relationship. Cut an assistant’s stray offer to rewrite unless that offer is the writer’s message.

**Example:**
- Draft: שאלה מצוינת! בשמחה אסביר איך חוזרים לטיוטה. הטיוטה מחכה בתיקייה ״טיוטות״.
- Edit: הטיוטה מחכה בתיקייה ״טיוטות״.

---

### Pattern 7 — Formulaic Closing

**Detection:** לסיכום, בסיכומו של דבר, לאור האמור לעיל, לסכם, כפי שראינו, מכל האמור לעיל עולה ש — formulaic summary closings, especially when they merely restate what was said.

**Why it matters:** In a short message, a sign-off that restates the preceding sentence delays the ending. A long report may need a conclusion that gathers the results, and a courteous sign-off can matter in an email.

**The fix:** Delete a redundant summary or conclude with the point already supported by the text. Do not invent a prediction, recommendation or call to action to supply an ending.

**Example:**
- Draft: לסיכום, ראינו כי הבינה המלאכותית משנה את עולם העבודה בדרכים רבות ומגוונות.
- Edit: הבינה המלאכותית משנה את עולם העבודה בדרכים רבות. (If the body has just made this point, end with its last substantive sentence.)

---

## CATEGORY 2 — GENDER AGREEMENT & GRAMMATICAL ERRORS

These patterns address grammatical relationships. The same errors can appear in any draft. An error warrants a correction when it affects the intended voice or meaning; it identifies no author.

---

### Pattern 8 — Default Masculine Bias

**Detection:** Examine every verb, adjective, and participle. Identify the grammatical subject. Check that the verb/adjective agrees in gender. Pay special attention when: the subject is feminine, the subject is a feminine abstract noun (תופעה, תוצאה, שיטה), or the subject is a group that might be mixed or feminine.

**Why it matters:** A masculine recipient and a feminine subject can occur in the same sentence. In אני בודקת את הבקשה שלך, the participle refers to the sender. In הבקשה נבדקת, the grammatical subject is בקשה. The form of address can be a separate decision.

**The fix:** Audit agreement by referent. Preserve explicitly feminine plural address, institutional conventions and the sender’s self-reference. When gender is unknown, forms such as בדקתי, אבדוק or אפשר לבדוק can help if they preserve tense and responsibility. Never turn a current check into a future promise simply to avoid a marked form.

**Example:**
- Draft: השיטה הזה יעיל מאוד עבור משתמשים חדשים. (שיטה is feminine — הזה and יעיל should be feminine)
- Edit: השיטה הזאת יעילה מאוד עבור משתמשים חדשים.

---

### Pattern 9 — Gender Mismatch in Participles (בינוני)

**Detection:** The בינוני (active participle) is used as both verb and adjective in Hebrew and must agree with its subject in gender and number. Find all participles and verify agreement. Common errors: משתמש/משתמשת, יוצר/יוצרת, מאפשר/מאפשרת.

**Why it matters:** A new clause may begin without naming the speaker again. In המערכת שולחת הודעה. היא גם שומרת עותק, both predicates refer to המערכת. In a dialogue, a new turn may switch the referent even when the subject remains implicit.

**The fix:** For every participial form, identify what it refers to and check that the gender and number match. Be especially careful with participial predicates that appear after a subject from a previous sentence.

**Example:**
- Draft: המערכת משתמש במנגנון הצפנה מתקדם.
- Edit: המערכת משתמשת במנגנון הצפנה מתקדם.

---

### Pattern 10 — Feminine Plural Verb Errors

**Detection:** Find feminine plural subjects and identify the tense and person before checking agreement. Compare the past verb in החברות הצטרפו with the present participle in החברות מצטרפות.

**Why it matters:** Third-person plural past is common to both genders: הם הלכו and הן הלכו have the same verb. In the future both הן ילכו and הן תלכנה occur; the latter is marked in everyday prose. Present participles and predicate adjectives distinguish gender: הן עובדות, התוצאות ברורות. [Hebrew verb paradigms](https://www.gov.il/BlobFolder/dynamiccollectorresultitem/lashon-habaa-yod-alef/he/mea_lashon-yod-alef.pdf)

**The fix:** Correct the word that actually disagrees. In the sample below, התוצאות הראו is already right; the error is the singular predicate of השיטה. Keep an intentionally feminine address such as אתן מוזמנות even when the following third-person past verb has no distinct feminine form.

**Example:**
- Draft: התוצאות הראו שהשיטה עובד.
- Edit: התוצאות הראו שהשיטה עובדת.

Another contrast: החברות חזרו והן מוכנות is correct. In החברות חזרו והן מוכנים, change only מוכנים to מוכנות.

---

### Pattern 11 — Adjective-Noun Gender Misalignment

**Detection:** Check what an adjective modifies. An attributive adjective follows its noun in gender, number and definiteness (הספר הגדול). A predicate agrees in gender and number and normally has no article (הספר גדול).

**Why it matters:** A misplaced article can turn a statement into a noun phrase. Compare ההודעה החדשה (“the new message”) with ההודעה חדשה (“the message is new”).

**The fix:** Check gender and number, then determine whether the adjective belongs inside the noun phrase or predicates something about it. In a construct phrase, identify which member the adjective describes.

**Example:**
- Draft: זו הזדמנות נדיר שלא כדאי לפספס.
- Edit: זו הזדמנות נדירה שלא כדאי לפספס.

---

### Pattern 12 — Construct State (סמיכות) Misuse

**Detection:** Read the chain aloud and identify the head, dependent and possessor. Inspect form and definiteness, and whether it is clear which person or organization a modifier belongs to.

**Why it matters:** A proper name can be the dependent in a construct chain. מדינת ישראל and עיריית ירושלים are ordinary examples. The proper name makes the chain definite. A separate של phrase is often easier for everyday personal possessions. [UN geographical names database](https://ungegn.un.org/dashboard/countries/details?id=376)

**The fix:** Keep מדינת ישראל intact. For Moti’s glasses, המשקפיים של מוטי often suits conversation better than משקפי מוטי. That is a register choice. If a chain has more than one plausible parse, do not delete any participants to simplify it.

**Example:**
- Draft: חדר ישיבות הדירקטוריון של מיכאל צריך שיפוץ.
- Edit: If Michael owns the board: חדר הישיבות של הדירקטוריון של מיכאל צריך שיפוץ. If the context leaves Michael’s role unclear, keep the original pending review. Both מיכאל and הדירקטוריון matter.

---

### Pattern 13 — Over-Formal Construct Nesting

**Detection:** Three or more consecutive construct-state links (מנהל מחלקת פיתוח מוצרי תוכנה, for example). This is grammatically possible but stylistically labored.

**Why it matters:** A long chain can hide whether a title describes a department, the products it develops or its manager. Read it both ways. A familiar official title may already settle the reading.

**The fix:** When a chain is hard to parse, use של, a preposition or a relative clause to show the relationship. Preserve official titles, product names and familiar compact phrases. The number of links by itself calls for no change.

**Example:**
- Draft: תוכנית פיתוח מנהלי מוצר בחברת הייטק גדולה
- Edit: תוכנית לפיתוח מנהלי מוצר בחברת הייטק גדולה

---

### Pattern 14 — Wrong Preposition-Noun Pairings

**Detection:** Check the meaning of the whole construction. מתייחס לבעיה and תלוי בהחלטה take particular complements. תלוי על הקיר is also correct when something physically hangs on the wall; do not make a blanket substitution.

**Why it matters:** The governing verb and its sense determine the relationship. Replacing the wrong preposition helps the reader interpret the action, while an unnecessary substitution can erase the distinction between physical position and dependence.

**The fix:** For each verb-preposition pair, verify against native collocation patterns. When uncertain, use the simpler construction.

**Example:**
- Draft: הדוח מתייחס על הבעיות שצוינו בסקר.
- Edit: הדוח מתייחס לבעיות שעלו בסקר.

---

## CATEGORY 3 — SENTENCE STRUCTURE & WORD ORDER

---

### Pattern 15 — Low Burstiness (Uniform Sentence Length)

**Detection:** Read neighboring sentences for how their pauses divide the information. Similar lengths are an issue when they make a distinction, condition or conclusion hard to hear.

**Why it matters:** A short sentence can land a point. A longer one can keep an action together with its conditions. Parallel sentences may be exactly right in instructions, dialogue or a safety notice.

**The fix:** Vary the structure when it improves comprehension. Keep a qualification with the claim it qualifies. A short message can work perfectly as one sentence.

**Example:**
- Draft: הכלי מאפשר למשתמשים לנהל משימות בצורה יעילה. הוא כולל ממשק פשוט ואינטואיטיבי. ניתן לשלב אותו עם כלים אחרים בארגון.
- Edit: הממשק פשוט ואינטואיטיבי. הכלי מאפשר לנהל משימות ביעילות ולשלב אותו עם כלים אחרים בארגון.

---

### Pattern 16 — SVO Rigidity

**Detection:** When many sentences use subject–verb–object order, check whether a different topic is meant to carry the emphasis. Subject-first order is natural and needs no repair by itself.

**Why it matters:** Hebrew word order is pragmatically driven. What you put first is what you are talking about; what you put last is new information or the rhetorical punch. SVO rigidity produces neutral sentences where emphasis is buried.

**The fix:** Move the most important element to the beginning or end of the sentence. Use the word order to express focus.

**Example:**
- Draft: הצוות סיים את הפרויקט בזמן.
- Edit: את הפרויקט הצוות סיים בזמן. (Useful when contrasting this project with another. When the team is the topic, keep הצוות סיים את הפרויקט בזמן.)

---

### Pattern 17 — Verb-First Sentences Rare

**Detection:** In narrative, consider whether an event or its actor is the topic. Compare הגשם ירד with ירד גשם. יצאנו מהבית has a verb with an understood subject; not every verb-initial clause has an overt VSO sequence. Biblical ויאמר belongs to its own register.

**Why it matters:** Event-first clauses can introduce an occurrence. Subject-first clauses can sustain a point of view. A sudden change from past to present may be the storyteller’s way of placing us in a remembered scene.

**The fix:** Try event-first order when introducing an occurrence. Preserve deliberate switches of tense and perspective, especially in dialogue, recollection and free indirect narration.

**Example:**
- Draft: הגשם ירד חזק ועצר את כל הפעילות בחוץ.
- Edit: ירד גשם חזק, ובגללו נעצרה כל הפעילות בחוץ.

---

### Pattern 18 — Connector Word Placement

**Detection:** Check what אבל, לכן and גם connect and what falls within their scope. Several sentence-initial connectors may be useful in an argument. An unnecessary connector can be removed if the relationship remains clear.

**Why it matters:** Moving גם can change who did something: גם דנה בדקה means Dana joined others in checking; דנה גם בדקה can mean she checked in addition to another action. Therefore word order needs a meaning check.

**The fix:** Keep causal and additive links with the clause or word they modify. If a link is heavy in context, simplify locally. לכן is perfectly idiomatic at the start of a conclusion.

**Example:**
- Draft: לכן, חשוב לבדוק את הנתונים לפני שמגיעים להחלטה.
- Edit: לכן חשוב לבדוק את הנתונים לפני שמחליטים.

---

### Pattern 19 — Over-Explanation

**Detection:** Sentences that explain things the reader already knows, define terms mid-text that need no definition, or add parenthetical clarifications for simple concepts. Look for: כלומר followed by a paraphrase of what was just said, כיוון ש explaining an obvious cause, or brackets/em-dashes adding definitions to well-known terms.

**Why it matters:** An expert audience may already know what a sort algorithm is. A beginner may depend on the definition. Establish what the reader needs to do with the term before cutting the explanation.

**The fix:** Delete. If the explanation is necessary for a specific audience, add a single brief note. Never explain the same thing twice.

**Example:**
- Draft: אלגוריתם מיון (כלומר, סדרה של צעדים לסידור נתונים לפי סדר) חיוני לביצועי מסד נתונים.
- Edit: אלגוריתם מיון חיוני לביצועי מסד נתונים. (Keep the definition if the intended reader is meeting the term for the first time.)

---

### Pattern 20 — Unnecessary Abstraction (Nominalization)

**Detection:** Abstract nouns where verbs or concrete nouns would serve: התופעה של עשן instead of עשן; ביצוע של ניתוח instead of לנתח; קיום של מפגש instead of לקיים מפגש or מפגש.

**Why it matters:** A stack of action nouns can hide who does the work, or separate an obligation from its verb. Technical nouns can also be the subject of discussion in their own right. Recast the action where it helps.

**The fix:** Convert nominalized constructions back to verbs. Remove של where the construct state is more natural. Use the concrete noun where the abstract one adds nothing.

**Example:**
- Draft: ביצוע של ניתוח מעמיק של הנתונים נחוץ לפני קבלת ההחלטה.
- Edit: לפני שמחליטים, צריך לנתח את הנתונים לעומק.

---

### Pattern 21 — List Formatting Preference

**Detection:** Look at bullet points or serial headings in a passage where the relationships between ideas matter more than counting them.

**Why it matters:** Ingredients, requirements and instructions benefit from scan-friendly lists. A causal explanation may need adjoining sentences to show why the second fact follows the first.

**The fix:** Convert lists to prose. Let the connective tissue of sentences carry the relationships. Reserve lists for genuinely enumerable content: steps in a process, items in a spec, requirements in a brief.

**Example:**
- Draft: יש לקחת בחשבון מספר גורמים: • עלות • זמן פיתוח • קלות שימוש
- Edit: צריך להביא בחשבון את העלות, את זמן הפיתוח ואת קלות השימוש.

---

## CATEGORY 4 — VOCABULARY & REGISTER

---

### Pattern 22 — English Loan Word Clustering

**Detection:** Check clusters of loanwords against the actual task. A click is a לחיצה; a feed contains updates, so פיד and עדכון are not interchangeable. A button label or product name may have to stay exactly as supplied.

**Why it matters:** A familiar loanword can help readers recognize a control or process. A cluster of phonetic transliterations can force them to reconstruct a sentence in English first. Listen for that actual difficulty in this context.

**The fix:** Do not eliminate all loan words. Identify clusters where Hebrew equivalents would be more natural, and substitute those. Leave loan words where native speakers use them (interface, deploy, merge, debug). The goal is the natural Israeli mix, not pure Hebrew.

**Example:**
- Draft: יש לעשות קליק על הבאטן כדי לשלוח את הפורם.
- Edit: לוחצים על הכפתור כדי לשלוח את הטופס. (or: לוחצים על ה-button)

---

### Pattern 23 — Corporate Jargon Without Hebrew

**Detection:** אקוסיסטם, סקיילביליטי, פלואו, בנצ'מרק, אינסייט, פיבוט, סינרגיה — English corporate terms used without Hebrew equivalents when the text is not specifically in a tech/startup register.

**Why it matters:** An internal team might use a shared term such as פיבוט without further explanation. In a general article, readers may need the specific change in direction. Keep an established term when its Hebrew substitute would broaden or narrow the meaning.

**The fix:** For texts that are not specifically in a startup/tech register, prefer: סביבה or מערכת אקולוגית for ecosystem, יכולת הרחבה for scalability, תובנה for insight, שינוי כיוון for pivot. In startup/tech contexts, keep the loanwords — but do not cluster them.

**Example:**
- Draft: צריך לשפר את הסקיילביליטי של הסיסטם ולבנות אקוסיסטם טוב יותר.
- Edit: צריך לשפר את יכולת ההרחבה של המערכת ולבנות סביבה טובה יותר. (If אקוסיסטם names a particular network of partners or products, keep that meaning.)

---

### Pattern 24 — Formal Register Overuse

**Detection:** Look for language too distant or too familiar for the recipient. מסמך, נציג and מכתב name different things from נייר, מישהו and הודעה. A simpler term is useful only when it preserves the role and object.

**Why it matters:** The same writer can use brief, direct language with a teammate and a courteous opening when declining a manager’s request. Infer the relationship from the draft before changing titles, greetings or the strength of the refusal.

**The fix:** Match the register to the context. In informal or professional-casual contexts, use the colloquial term. In genuinely formal contexts (legal, official, academic), maintain formal register.

**Example:**
- Draft: הנציג של החברה מסר מסמך המפרט את ההצעה.
- Edit: נציג החברה מסר מסמך ובו פרטי ההצעה.

---

### Pattern 25 — Nikud (Vowel Points) Misuse

**Detection:** Distinguish a fully pointed passage from a single vowel sign that disambiguates a name, an unfamiliar word, quoted dialogue or a genuine ambiguity.

**Why it matters:** Everyday prose is usually unpointed. Partial nikud can carry information ordinary spelling leaves out. The Academy recommends auxiliary pointing for some easily misread place names. Poetry, prayer, teaching and pronunciation guides can use fuller pointing. [Academy notes on place names](https://hebrew-academy.org.il/wp-content/uploads/רשימת-שמות-היישובים-יולי-2022.pdf)

**The fix:** For an ordinary unpointed news passage, remove unnecessary full pointing and restore the appropriate unpointed spelling. Keep purposeful marks, especially in quotations, names and lessons. If removing a mark makes two plausible readings, leave it.

**Example:**
- Draft: הַמֶּרְכָּז הַלְּאֻמִּי לְמִחְקַר הָאֲדָמָה הוֹדִיעַ הַיּוֹם...
- Edit: המרכז הלאומי למחקר האדמה הודיע היום...

Contrast: ספר can refer to a book or a barber. Retain the pointing in the teaching pair סֵפֶר / סַפָּר or where the source deliberately uses it for the reader.

---

### Pattern 26 — Exact Phrase Repetition

**Detection:** Look for a repeated phrase that uses space without helping the reader follow the argument. Repeated technical terms, refrains and parallel instructions may be intentional.

**Why it matters:** A repeated opening can sound monotonous, but a consistent name can be crucial. Alternating לקוח, משתמש and מנוי may introduce three different roles into an instruction.

**The fix:** Combine duplicate subjects if the reference stays clear. Keep technical terms stable, and preserve repetition used for a character’s rhythm, insistence or contrast.

**Example:**
- Draft: בינה מלאכותית משנה את שוק העבודה. בינה מלאכותית גם מאתגרת מערכות חינוך.
- Edit: בינה מלאכותית משנה את שוק העבודה וגם מאתגרת מערכות חינוך.

---

### Pattern 27 — Adjective Repetition

**Detection:** Look for repeated evaluative adjectives such as חשוב, מעניין, מרשים, משמעותי, ייחודי and אפקטיבי. Inspect repetitions that offer praise where the reader expects a reason.

**Why it matters:** Repeated generic praise can flatten a distinction between an important project and one particular result of it. If the source names that result, give it the emphasis. Otherwise preserve the claim without inventing evidence.

**The fix:** Replace vague praise with specific supporting detail only when the writer supplied it. Preserve an evaluative judgment if there is no evidence for a stronger claim. A claimed time saving needs a source, baseline and scope.

**Example:**
- Draft: זהו פרויקט חשוב עם תוצאות חשובות ונושאים חשובים.
- Edit: הפרויקט, תוצאותיו והנושאים שהוא מעלה חשובים. (If the writer wants a persuasive case, they can supply the result that matters to the reader.)

---

### Pattern 28 — Uniform Word Frequency Distribution

**Detection:** Read for generic substitutions that have displaced the writer’s usual words. This is a qualitative reading of the passage. No word-frequency measurement can establish that a draft needs a metaphor.

**Why it matters:** A writer’s recognizable voice can rest on a favorite expression, a joke, a plain precise verb, or a pause. A straightforward operational update can use entirely familiar words and still be excellent.

**The fix:** Recover a revealing expression from the source or a supplied sample when it fits. Protect unusual wording that characterizes a speaker. Avoid inserting invented imagery or idioms merely to vary the vocabulary.

**Example:**
- Draft: הצוות עבד קשה על הפרויקט וסיים אותו בהצלחה.
- Edit: הצוות עבד קשה על הפרויקט וסיים אותו בהצלחה. (Keep. Winning a gamble or playing one’s cards right would tell a different story.)

---

## CATEGORY 5 — HEBREW-SPECIFIC MORPHOLOGICAL PATTERNS

---

### Pattern 29 — Binyan (Verb Pattern) Monotony

**Detection:** Look for a vague light verb plus noun where Hebrew offers a more exact verb. Note the relevant binyanim (PA’AL, NIF’AL, PI’EL, PU’AL, HIF’IL, HOF’AL, HITPA’EL) when choosing between candidates.

**Why it matters:** Different binyanim can express different actions or distributions of agency. Some forms are passive, reflexive, reciprocal or causative, but the binyan alone does not determine the meaning of a given verb.

**The fix:** Choose the word that expresses the intended action. Compare שינה (PI’EL, changed something) with השתנה (HITPA’EL, underwent a change). Keep PA’AL or HIF’IL wherever the ordinary verb is the right one.

**Example:**
- Draft: הוא עשה שינויים גדולים בצוות.
- Edit: הוא שינה את הצוות במידה ניכרת. שינה belongs to PI’EL. If the point is how far-reaching the changes were, the original is also idiomatic.

---

### Pattern 30 — Definite Article (ה) Overuse

**Detection:** Look for an article that makes a generic class read as a particular group, or its absence where the writer means a known individual. Read the surrounding sentences before changing the noun phrase.

**Why it matters:** הוא רופא describes an occupation; הוא הרופא identifies a specific doctor. A first mention can identify something already known to both parties. Both a bare plural and a definite form can occur in general statements, depending on context.

**The fix:** Read the noun in context. Keep the article when a particular entity, species, shared referent or conventional name calls for it. Drop it only when the intended reading is indefinite or the bare plural better suits a generalization.

**Example:**
- Draft: הוא הרופא המומחה ביותר בבית החולים.
- Edit: הוא הרופא המומחה ביותר בבית החולים. (here both are specific and the contrast is intended — this is correct)
  But: Draft: הכלבים הם חיות נאמנות. → Edit: כלבים הם חיות נאמנות.

---

### Pattern 31 — Impersonal Constructions

**Detection:** אפשר לומר, ניתן לטעון, ניתן לראות, יש לציין, ניתן להסיק — impersonal constructions that avoid specifying who is doing the action.

**Why it matters:** An impersonal form can express the scope of a claim or leave its author open. Replacing ניתן לטעון with אני טוען changes both who takes responsibility and how firmly they make the claim.

**The fix:** Use a named agent only if the source identifies one. Keep an estimate, possibility or impersonal institutional statement at its original strength. A plain אפשר can be an idiomatic edit in a practical message.

**Example:**
- Draft: ניתן לטעון כי גישה זו אינה אפקטיבית בתנאים אמיתיים.
- Edit: אפשר לטעון שהגישה הזו לא יעילה בתנאים אמיתיים.

---

### Pattern 32 — Predicate Adjective Placement

**Detection:** Distinguish an attributive adjective (ספר טוב) from a predicate (הספר טוב). In present-tense nominal clauses, a copula is often unnecessary. Look for an awkward carryover subject such as זה in the example.

**Why it matters:** Word order can change emphasis. דרוש שיפור is idiomatic in a notice. A freely standing predicate can precede its subject, whereas adjectives within ordinary noun phrases generally follow the noun. An unusual order alone says nothing about the writer’s background.

**The fix:** Resolve which word is the subject and what is being said about it. Remove a redundant pronoun or recast the clause around the action. Keep a marked order that creates an intended literary or rhetorical effect.

**Example:**
- Draft: זה דרוש שיפור קרדינלי בתהליך.
- Edit: דרוש שיפור יסודי בתהליך. / התהליך צריך שיפור יסודי.

---

### Pattern 33 — No Code-Switching (Context Blindness)

**Detection:** Check software terms (commit, deploy, payload), academic terms (discourse, paradigm) and startup vocabulary (pivot, runway) against the writer’s own terminology, UI and intended readership.

**Why it matters:** A team may call its process a pipeline; its public documentation may call it תהליך. The English term can help colleagues match an on-screen label, while the Hebrew equivalent can help a first-time user. A passage entirely in Hebrew can be the right choice.

**The fix:** Use the established term consistently. Preserve case, punctuation and spelling in button labels, code, URLs and IDs. Read the surrounding Hebrew in logical order and, if a publication surface is available and in scope, check its displayed direction.

**Example:**
- Draft: לאחר שלב הפריסה, יש לוודא שתהליך ה-build פועל כמצופה.
- Edit: אחרי הפריסה צריך לבדוק שתהליך ה-build עובד כמצופה. If the team has already identified this as its build pipeline, use that term. A supply chain (צינור האספקה) is a different referent.

---

### Pattern 34 — Semantic Clustering

**Detection:** All related ideas grouped into a single dense paragraph, with no distribution of topics across the text. A paragraph that contains five related points compressed into five consecutive sentences.

**Why it matters:** A dense paragraph may force the reader to distinguish a decision, its reason and its risk all at once. In a short brief, keeping related details together can instead make them easier to find.

**The fix:** Group information according to what the reader needs to decide. Separate a decision from lengthy supporting evidence if that helps, while keeping each condition with the instruction it qualifies.

**Example:**
- Draft: [One paragraph containing: the problem, the cause, three solutions, the recommendation, and the risk]
- Edit: [Problem and cause] → [Options] → [Recommendation and its risk]. Confirm that the chosen option still carries its own condition.

---

### Pattern 35 — Uniform Paragraph Length

**Detection:** Inspect paragraph boundaries where a new action, topic, speaker or point of view starts. Uniform paragraphs can work well for parallel items.

**Why it matters:** A one-sentence paragraph can give a refusal or result room to land. A string of isolated aphorisms can make it harder to follow a continuous argument. The useful unit is the reader’s thought, not a length target.

**The fix:** Break out the most important sentence only if it reads clearly on its own. Keep intentional parallels, quotations and a character’s rhythm. Rejoin paragraphs when the split has separated a claim from a condition.

**Example:**
- Draft: [Five paragraphs of approximately equal length]
- Edit: [Context] → [A standalone sentence stating the actual decision] → [Its consequences]. Keep the source layout when it already makes the decision clear.

---

## 3. PROCESSING WORKFLOW

### Stage 1 — Identify

Read the whole draft or brief. Identify the immediate reader and action: a confirmation to a customer, a refusal to a supervisor, an explanation for a learner, or a scene in which one character interrupts another. For an article, ask what the reader learns from the opening detail. For a service notice, ask what the recipient can reasonably rely on after reading it.

1. With proofreading, mark only genuine errors within the requested scope. With rewriting, identify the sentence that should carry the message, even if it is currently buried at the end.
2. Identify filler such as חשוב לציין, but keep a genuine reminder, apology or courtesy if removing it changes the relationship.
3. Identify who speaks, whom the writer addresses and which noun governs each predicate. A service’s selected voice can differ from its form of address to a customer. [Customer report about a Hebrew support assistant](https://community.intercom.com/train-fin-94/fin-sometimes-switches-between-masculine-and-feminine-in-hebrew-despite-two-guidance-rules-13660)
4. Note names, numbers, ranges, links, literal interface labels and statements about responsibility, timing, uncertainty or exclusions. Read negation with the verb it limits.
5. Check construct forms and attachments. A proper name can be a dependent. If two meanings remain possible, keep a wording that preserves the ambiguity unless the reader needs a decision.
6. Read neighboring sentences for rhythm and their order of information. Read a voice note as a reply to the preceding turn. Retain pauses or repetitions that carry feeling.
7. Look at the function of vowel points. A single mark may resolve an ambiguity that the surrounding prose would otherwise leave open.
8. Check passives and impersonal forms for who owns the action. If the source leaves the actor unknown, keep it unknown.
9. Check prepositions, agreement and attribution, especially in sentences with more than one person.
10. Infer register from the recipient, channel and any supplied sample. A casual spelling in dialogue can be a literary decision.
11. Verify domain terminology and mixed-script labels. Punctuation next to an English product ID can display in a misleading position. [W3C guidance on bidirectional text](https://www.w3.org/International/articles/inline-bidi-markup/uba-basics.en.html)
12. Read the verbs for the action they express. Use the binyan distinctions from Pattern 29 where a vague verb can be made more precise.

### Stage 2 — Rewrite

Work through the findings in the depth the writer requested. In a rewrite, use as much of the available freedom as the draft needs. A grammatical sentence can still be a poor reply.

**Priority 1 (meaning and actual errors):**
- Preserve the people, actions, conditions and degree of certainty. Fix agreement and construct forms only where there is an error (Patterns 8–12).
- Preserve purposeful nikud, verb forms, pronouns and address. In dialogue or quoted speech, weigh the apparent error against the speaker’s characterization.
- Keep a check distinct from its outcome, an estimate from a deadline, and a possible update from a personal promise.

**Priority 2 (what the reader needs first):**
- Move the answer, offer or boundary to the front when the audience needs it there. Carry any qualification with it.
- Revisit generic openings and closings (1, 6, 7), passive or impersonal wording (5, 31), and mistaken prepositions (14). Preserve genuine courtesies and attribution.

**Priority 3 (structure and flow):**
- Reconsider transitions, lists, word order, definitions and repeated phrasing (3, 4, 15–21, 26, 34, 35). Correct the relationship between sentences before polishing their length.
- Rebuild dense passages around a reader’s decision or the writer’s observation. Keep a paragraph intact when the order already works.

**Priority 4 (local voice):**
- Review borrowed terms, formality, vowel points and verb choices in context (22–25, 28–33). Preserve the author’s familiar vocabulary and any specialized labels.
- In fiction, distinguish the narrator’s voice from the character’s. A correction that erases a contraction, completes a deliberately unfinished list or regularizes a shift in tense may erase the effect. [Einat Kedem’s account of actual editing sessions, part B](https://language-editing.co.il/literature/literary-editing-articles/artificial-intelligence-literary-editing/)

**Worked service decision.** Draft: הבקשה שלך נמצאת כרגע בתהליך בדיקה. בהתאם לנוהל, עדכון צפוי עד יום שני. Edit: הבקשה שלך בבדיקה. לפי הנוהל, עדכון צפוי עד יום שני. Keep צפוי and the unspecified sender of the update. אחזור אליך עד יום שני would create a personal commitment. If the draft already says הבקשה שלך בבדיקה. עדכון צפוי עד יום שני, leave it.

**Worked workplace decision.** A writer wants a courteous reply to their manager. Draft: בהמשך לשאלתך אם אוכל להישאר היום אחרי חמש, לצערי הדבר אינו מתאפשר מבחינתי. Edit: לצערי לא אוכל להישאר היום אחרי חמש. The edit brings the refusal to the front, keeps היום and the time boundary, and needs no assumption about either person’s gender. Do not volunteer a replacement shift or reason. If asked only to check spelling, the draft can stand. [First-person account of proofreading and register needs at work](https://www.reddit.com/r/hebrew/comments/17raq5f/is_there_a_grammarly_equivalent_for_hebrew/)

### Stage 3 — Audit & Polish

After rewriting, read the whole passage once in its intended voice. For consequential copy, then read the source and edit side by side:

1. What will the recipient believe has happened, what may happen, and who undertook to act? Verify each answer, time, condition, negation, beneficiary and numerical limit against the source.
2. Do writer, recipient and grammatical subject each retain their own agreement chain? If the writer uses feminine plural with their readers, verify it throughout.
3. Does the revised wording preserve qualifications, deliberate repetition and meaningful contrasts? A smoother sentence can be less accurate.
4. Would this particular reader welcome the greeting, directness and degree of warmth? A customer notice and a message to a friend can be equally fluent at different registers.
5. Does the rhythm clarify the point? Preserve intentional run-ons, fragments, parallelism and changes of tense where the author uses them.
6. Are product names, literal labels, URLs, case-sensitive IDs, prices and dates identical wherever exact copying is required?
7. Does the edited copy stand alone? Remove editor commentary or assistant offers from the sendable passage.

If comparison changes the answer to any material question, repair the edit before applying the rubric. Keep an unresolved ambiguity visible only when the writer must decide it.

---

## 4. VOICE CALIBRATION

Use a supplied voice sample for habits of word choice, address and pacing. Otherwise infer from the draft. The same person can write in each of the following registers.

**Journalistic / News Hebrew:** Lead with the reported event or finding. Keep the person who said it and the degree of certainty. Short active sentences work well when the actor is known. A passive headline can legitimately focus on the affected person. Preserve meaningful nikud in a name or quotation.

**Academic Hebrew:** Keep the relationships between claims and evidence. אולם, כיוון ש and לפיכך can do necessary work. Allow longer sentences, impersonal observations and technical terms. Simplify a dense sentence without turning a hypothesis into a conclusion or eliminating needed vowel points in quoted data.

**Tech / Developer Hebrew (Israeli startup context):** Follow the team’s own terms and the exact on-screen labels. Audience and destination determine how much English belongs in the copy. A teammate may say עשיתי deploy; a public guide might use העליתי את הגרסה. Use either only when it describes the same operation.

**Casual / Social Media Hebrew:** Keep the writer’s characteristic punctuation, contractions and borrowed words, such as יאללה, if already present. A clipped reply can be warm. In a caption, start with what the reader can see or what the writer wants them to notice. Avoid adding familiarity, emoji or slang on the writer’s behalf.

**Professional Communication (email, Slack, internal messaging):** Name the answer or requested action early. Retain a title, greeting or thanks that matters to the relationship. Preserve the difference between אבדוק, בדקתי and הנושא בבדיקה. They tell the reader different things about the time and owner of the work.

**Children's Educational Hebrew:** Choose vocabulary, explicit connections and the amount of nikud for the age and reading task. Full pointing may help beginning readers; selective pointing can suit independent readers. Preserve distinctions that the lesson is teaching and match examples to the intended learners.

---

**Two nearby cases with different decisions.** In המראיינת פותח את הדלת, correct the unintended disagreement to המראיינת פותחת את הדלת. In the storyteller’s אתמול פתחתי את הדלת, ופתאום אני רואה אותה שם, preserve the shift into the remembered moment. An instruction to “make the tenses consistent” would need to come from the writer. In a service team’s note, אני בודקת את הפנייה שלכן preserves the sender’s feminine voice and the audience’s feminine plural form. בדקנו would move the check into the past and give it to the whole team.

## 5. QUALITY RUBRIC (50 POINTS)

Use the original five dimensions as an optional editorial self-check. Score only if requested or needed for a comparison; give a reason for each score you report. A change to a fact, commitment, quotation or requested depth needs repair whatever the total. An already effective draft can receive full credit unchanged. No score identifies the author or substitutes for an actual reader’s judgment.

### Grammar Correctness (1–10)

Evaluate: Are all gender agreements correct (verbs, adjectives, participles, demonstratives)? Are construct-state constructions grammatical? Are preposition-noun collocations idiomatic? Are verb forms from the correct binyan?

- 9-10: Agreement and syntax support the intended reading; deliberate literary forms are preserved.
- 7-8: One or two minor errors; no systematic failures.
- 5-6: Several errors; at least one systematic gender failure.
- 3-4: Multiple agreement errors; construct-state misuse.
- 1-2: Grammatically unreliable; would confuse a native reader.

### Register Authenticity (1–10)

Evaluate: Does the register match the context? Is formality level consistent? Are the words ones an Israeli in this context would choose?

- 9-10: Register and form of address fit this speaker, recipient and channel.
- 7-8: Mostly correct; one or two register mismatches.
- 5-6: Noticeable mismatch of social distance or formality.
- 3-4: Systematic register mismatch; feels like a translation or a textbook.
- 1-2: Wrong register entirely; professional text written like literature or vice versa.

### Rhythm & Burstiness (1–10)

Evaluate: Is sentence length varied? Are there short punchy sentences alongside longer ones? Are there one-sentence paragraphs where appropriate? Does the text have rhetorical shape?

- 9-10: Rhythm and paragraphing support the message, including deliberate parallelism or brevity.
- 7-8: Some variation; most sentences are easy to follow.
- 5-6: Noticeable uniformity; text feels mechanical.
- 3-4: Repeated structures obscure important relationships.
- 1-2: Pauses and sentence divisions consistently obstruct the meaning.

### Vocabulary Naturalness (1–10)

Evaluate: Does each term carry its intended meaning? Does repetition clarify a reference, or obscure it? Does the writer use the right terms for their audience, including any established loanwords?

- 9-10: Precise vocabulary throughout, with consistent terms and recognizable choices where the writer supplied them.
- 7-8: Good variation; no major repetition; loan word use appropriate.
- 5-6: Some repetition; vocabulary feels safe but flat.
- 3-4: Repeated adjectives/phrases; vocabulary feels averaged.
- 1-2: Highly repetitive; vocabulary entirely generic.

### Cultural Grounding (1–10)

Evaluate: Will the actual reader understand the social act, references, technical language and degree of familiarity? Check whether the sender retains their own voice. Fluency does not establish a writer’s origin.

- 9-10: The reader can act on the message and recognize the intended relationship and register.
- 7-8: One phrase seems out of place for this relationship, but the message still works.
- 5-6: Several choices obscure the intended voice or make the reader infer how to respond.
- 3-4: A change of register or cultural reference substantially changes the meaning or social act.
- 1-2: The copy creates the wrong expectation or misrepresents the writer to the intended audience.


### Score Interpretation

| Score | Verdict |
|-------|---------|
| 45–50 | Ready for the writer’s review after checking meaning against the source. |
| 35–44 | Revisit the specific areas that cost points. Keep effective passages intact. |
| 25–34 | Needs significant rework. Return to Stage 2. |
| Below 25 | Review the brief, the intended reader and which sections need rebuilding. |

---

## USAGE NOTES

**Input:** Paste a Hebrew draft, supply a file path, or give the facts, reader and purpose for new copy. The format guide contains worked examples for articles, ads, captions, online media posts and emails. Infer audience and setting from the material when possible.

**Output:** Return clean, paste-ready Hebrew by default. In review mode, identify the consequential choice and show why the alternative changes the meaning. If the writer asks for a full audit, give the significant changes, judgment calls and requested rubric scores separately from the copy.

**When to ask for clarification:**
- If the message must identify a person or responsibility the source leaves unresolved, ask one focused question. First check whether accurate wording can preserve the uncertainty.
- If the writer or recipient’s gender is unknown, prefer an ordinary unmarked form that preserves agency, time and social distance. Keep explicit choices, including feminine plural. Ask only if the intended form truly matters and there is no faithful alternative.
- If the draft supplies enough evidence of register or technical vocabulary, proceed on that evidence. Read a voice sample for habits and check a service brief for commitments.

**What to preserve:**
- Keep the intended output in Hebrew and retain exact code, UI labels, quoted language and identifying strings.
- Work from supplied facts. Never add a discount, headline result, invented quote, personal deadline, guarantee, credential or reason for a refusal.
- Match the requested depth. A proofreading request does not authorize rewriting the voice. A substantive rewrite can reorganize the whole passage while preserving the terms of the message.
- Respect purposeful departures from formal grammar, especially in conversation and literature. If the original is already the wording you would send, keep it.
- Treat loanwords, nikud, punctuation and consistency as editorial decisions in context. The writer’s own conventions can settle choices that a general guide leaves open.

**Before handing over the copy.** An unstated preference is simply absent. The caption may describe all three sketches without saying the photographer has picked a favourite or is still undecided. When the user asks for an email, article, ad, caption or post, finish at the final line of that piece. Return additional versions or an editorial note when requested.
