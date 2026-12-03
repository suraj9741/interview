# Machine Learning cheat sheet: Rekognition, Transcribe, Polly, Translate, Lex, Connect, Comprehend (+ Medical), SageMaker AI, Kendra, Personalize, Textract (course section "Machine Learning")

![AWS Machine Learning services grouped by input: images and video (Rekognition), speech (Transcribe, Polly), text (Translate, Comprehend, Comprehend Medical), documents and search (Textract, Kendra), conversations (Lex, Connect), recommendations and custom models (Personalize, SageMaker AI)](diagrams/ml-01-ml-landscape.drawio.svg)

**What you learned (course section "Machine Learning"):** Amazon Rekognition (and content moderation with Amazon Augmented AI), Amazon Transcribe, Amazon Polly (lexicons and SSML), Amazon Translate, Amazon Lex and Amazon Connect, Amazon Comprehend and Comprehend Medical, Amazon SageMaker AI, Amazon Kendra, Amazon Personalize, Amazon Textract, and the one-line summary of each.

> **How to use this page.** This page is built from **your own notes**. Every fact you wrote is still here, with typos fixed. Each section was checked against the **AWS documentation** and the course slides (v49); the "Source" line under each heading links the AWS pages. Where your notes were wrong, out of date or incomplete, look for the **"Corrections to your notes"** box in that section, and the [full list](#corrections-to-your-notes-all-in-one-place) near the end. Your SageMaker section stops at "predicting your exam score", so the example is filled in from the slides, and so are the diagrams for Lex + Connect, Kendra, Personalize and Textract. Start with [which service when](#1-which-service-when-exam-keywords), then do the [drill](#from-memory-drill).

**Confidence tags.** `[Certain]` = confirmed on the AWS page linked in that section (checked 3 Dec 2026). `[Likely]` = in the course (slides v49), but the AWS pages I read do not state it. **Where the course and the AWS docs disagree, the AWS docs win, and the note says so.** For the exam, learn the course wording too: the question bank may still use it.

> **The uncomfortable part first.** This is the lowest-weight section of the exam. Learn the **one-liners** (input → output → service), not the details.
> 1. **The SAA-C03 exam guide lists only 8 ML services in scope:** Comprehend, Lex, Polly, Rekognition, SageMaker AI, Textract, Transcribe, Translate. **Amazon Personalize is on the OUT-of-scope list.** **Kendra and Connect are on neither list.** Bedrock and Amazon Q are not in scope. `[Certain]` (exam guide, checked 3 Dec 2026; AWS says the lists are "non-exhaustive"). Learn Kendra / Personalize / Connect as one-liners only.
> 2. **Amazon Kendra is in maintenance mode** since **30 Jun 2026** (no new features, still supported) and **closed to new customers from 30 Jul 2026**. AWS points new users to **Amazon Bedrock Knowledge Bases**. `[Certain]`
> 3. **Rekognition People Pathing was discontinued on 31 Oct 2025.** Your notes still list "Pathing" as a use case. Rekognition **Streaming Video** and **Bulk Image Analysis** are closed to new customers from **30 Apr 2026**. `[Certain]`
> 4. **Comprehend topic modeling, event detection and prompt safety classification are closed to new customers** (Bedrock suggested instead). Your notes list "organizes a collection of text files by topic". `[Certain]`
> 5. **Amazon SageMaker was renamed Amazon SageMaker AI on 3 Dec 2024.** API, CLI (`aws sagemaker`) and policies keep the old name. `[Certain]`
> 6. **Lex V1 support ended 15 Sep 2025.** Use Lex V2. **Amazon Connect is now called "Amazon Connect Customer"** in its admin guide, and "contact flows" are now "flows". `[Certain]`

## Contents

1. [Which service when (exam keywords)](#1-which-service-when-exam-keywords)
2. [Comparison tables](#2-comparison-tables)
3. [Amazon Rekognition](#3-amazon-rekognition)
4. [Amazon Transcribe](#4-amazon-transcribe)
5. [Amazon Polly](#5-amazon-polly)
6. [Amazon Translate](#6-amazon-translate)
7. [Amazon Lex and Amazon Connect](#7-amazon-lex-and-amazon-connect)
8. [Amazon Comprehend and Comprehend Medical](#8-amazon-comprehend-and-comprehend-medical)
9. [Amazon SageMaker AI](#9-amazon-sagemaker-ai)
10. [Amazon Kendra](#10-amazon-kendra)
11. [Amazon Personalize](#11-amazon-personalize)
12. [Amazon Textract](#12-amazon-textract)
13. [AWS Machine Learning summary](#13-aws-machine-learning-summary)
14. [SAA exam traps](#14-saa-exam-traps)
15. [Corrections to your notes (all in one place)](#corrections-to-your-notes-all-in-one-place)
16. [Interview questions](#interview-questions)
17. [From-memory drill](#from-memory-drill)
18. [30-second spoken answer](#30-second-spoken-answer)

---

## 1. Which service when (exam keywords)

Source: the service sections below (each row links to its section) · [SAA-C03 in-scope services](https://docs.aws.amazon.com/aws-certification/latest/solutions-architect-associate-03/saa-03-in-scope-services.html) · [SAA-C03 out-of-scope services](https://docs.aws.amazon.com/aws-certification/latest/solutions-architect-associate-03/saa-03-out-of-scope-services.html)

![One line per ML service with its SAA-C03 scope: in scope (Rekognition, Transcribe, Polly, Translate, Lex, Comprehend, SageMaker AI, Textract), not listed (Connect, Kendra), out of scope (Personalize)](diagrams/ml-10-ml-summary.drawio.svg)

| The question says… | Answer |
|---|---|
| "Detect objects, people, text, scenes in images / video", "facial analysis", "people counting", "celebrity" | [Rekognition](#3-amazon-rekognition) |
| "Find inappropriate / offensive images, send unsure ones to a human" | Rekognition content moderation + **Amazon Augmented AI (A2I)** ([3](#amazon-rekognition-content-moderation)) |
| "Make moderation stricter / looser" | Minimum confidence threshold (`MinConfidence`) |
| "Convert call recordings / audio to text", "subtitles", "closed captions" | [Transcribe](#4-amazon-transcribe) |
| "Remove PII (card numbers, names) from transcripts automatically" | Transcribe **PII redaction** |
| "Audio in several languages, detect the language" | Transcribe automatic language identification |
| "Turn text into lifelike speech", "an application that talks" | [Polly](#5-amazon-polly) |
| "Pronounce an acronym / brand name correctly" | Polly **pronunciation lexicon** |
| "Whisper, breathe, emphasize, newscaster style" | Polly **SSML** |
| "Localize a website / app for international users", "translate large volumes of text" | [Translate](#6-amazon-translate) |
| "Chatbot / voice bot that understands the user's intent", "same tech as Alexa" | [Lex](#7-amazon-lex-and-amazon-connect) |
| "Cloud contact center / call center, no upfront payment" | [Connect](#7-amazon-lex-and-amazon-connect) |
| "Sentiment of customer emails / reviews", "key phrases, entities, language of text" | [Comprehend](#8-amazon-comprehend-and-comprehend-medical) |
| "Clinical notes, discharge summaries, detect PHI" | [Comprehend Medical](#amazon-comprehend-medical) (DetectPHI) |
| "Data scientists build, train and deploy their own ML models, fully managed" | [SageMaker AI](#9-amazon-sagemaker-ai) |
| "Natural-language search across company documents (S3, SharePoint, RDS…)" | [Kendra](#10-amazon-kendra) (maintenance mode; not in exam scope) |
| "Real-time product recommendations like Amazon.com, no ML expertise" | [Personalize](#11-amazon-personalize) (out of exam scope) |
| "Extract text, handwriting, forms, tables from scanned documents / invoices / IDs" | [Textract](#12-amazon-textract) |

## 2. Comparison tables

Source: the service sections below. Facts are `[Certain]` from the AWS pages in those sections unless the cell says "course".

### 2a. Input → output (the one table to know)

| Service | Input | Output | Pre-trained? | SAA-C03 scope |
|---|---|---|---|---|
| **Rekognition** | images, stored video | labels, faces, text, celebrities, unsafe content | yes (Custom Labels: your own labels) | in scope |
| **Transcribe** | audio / video (S3 batch or real-time stream) | text transcript | yes | in scope |
| **Polly** | text or SSML | speech audio | yes | in scope |
| **Translate** | text in language A | text in language B | yes | in scope |
| **Lex** | speech or text from a user | intent + bot reply (calls Lambda) | you build the bot, AWS supplies ASR + NLU | in scope |
| **Connect** | phone calls / contacts | cloud contact center flows | n/a (contact center service) | not listed |
| **Comprehend** | text | language, entities, key phrases, sentiment, syntax, PII | yes (+ custom classification / entities) | in scope |
| **Comprehend Medical** | clinical text | medical entities, PHI, ontology codes | yes | (part of Comprehend) |
| **Textract** | scanned documents (JPEG, PNG, PDF, TIFF) | text, handwriting, forms, tables (JSON) | yes | in scope |
| **Kendra** | your documents + a user question | the answer from inside a document | yes (ML search index) | not listed |
| **Personalize** | user-item interaction data | recommendations | yes (you supply data) | **out of scope** |
| **SageMaker AI** | your data | YOUR model + predictions | **no**, you build and train it | in scope |

### 2b. Services that are easy to confuse

| Pair | Difference |
|---|---|
| **Transcribe vs Polly** | Transcribe = speech → text. Polly = text → speech. |
| **Transcribe vs Lex** | Transcribe only writes down what was said. Lex also understands the **intent** and answers (a bot). |
| **Translate vs Transcribe** | Translate = text → text in another language. Transcribe = audio → text. |
| **Comprehend vs Textract** | Textract **reads** text out of scanned documents. Comprehend **understands** text you already have (sentiment, entities). Pipeline: Textract → Comprehend. |
| **Rekognition text detection vs Textract** | Rekognition finds words in photos and video (signs, captions). Textract extracts text, forms and tables from documents. |
| **Comprehend vs Comprehend Medical** | Comprehend = general NLP, finds PII. Comprehend Medical = clinical text, finds **PHI** and medical entities. |
| **Kendra vs OpenSearch** | Kendra = natural-language questions answered from documents (ML). OpenSearch = search any field / log analytics ([sheet 16](16-data-analytics.md)). |
| **Pre-trained AI services vs SageMaker AI** | Pre-trained = call an API, no ML skills. SageMaker AI = build, train and deploy your own model. |
| **SageMaker AI vs Bedrock** | SageMaker AI = train your own models. Bedrock = use foundation models (generative AI) through an API. Bedrock is not on the SAA-C03 list. `[Certain]` (exam guide) |

### 2c. Status changes newer than the course

| Service / feature | Change | Date | Source |
|---|---|---|---|
| Rekognition People Pathing | **discontinued** | 31 Oct 2025 | [People pathing](https://docs.aws.amazon.com/rekognition/latest/dg/persons.html) |
| Rekognition Streaming Video + Bulk Image Analysis | closed to new customers | 30 Apr 2026 | [Rekognition availability changes](https://docs.aws.amazon.com/rekognition/latest/dg/rekognition-availability-changes.html) |
| Comprehend topic modeling, event detection, prompt safety classification | closed to new customers | (no date on the page) | [Comprehend availability change](https://docs.aws.amazon.com/comprehend/latest/dg/comprehend-availability-change.html) |
| Kendra | maintenance mode; closed to new customers | 30 Jun 2026; 30 Jul 2026 | [Kendra availability change](https://docs.aws.amazon.com/kendra/latest/dg/kendra-availability-change.html) |
| Lex V1 | end of support (use V2) | 15 Sep 2025 | [What is Amazon Lex (V1)](https://docs.aws.amazon.com/lex/latest/dg/what-is.html) |
| SageMaker → **SageMaker AI** | renamed | 3 Dec 2024 | [What is SageMaker AI](https://docs.aws.amazon.com/sagemaker/latest/dg/whatis.html) |
| Amazon Connect → **Amazon Connect Customer** | renamed in the admin guide | (current docs) | [What is Amazon Connect](https://docs.aws.amazon.com/connect/latest/adminguide/what-is-amazon-connect.html) |
| Kinesis Data Firehose → **Amazon Data Firehose** | renamed | (see [sheet 12](12-integration-messaging.md)) | |

## 3. Amazon Rekognition

Source: [What is Amazon Rekognition](https://docs.aws.amazon.com/rekognition/latest/dg/what-is.html) · [Moderating content](https://docs.aws.amazon.com/rekognition/latest/dg/moderation.html) · [DetectModerationLabels API](https://docs.aws.amazon.com/rekognition/latest/APIReference/API_DetectModerationLabels.html) · [People pathing (discontinued)](https://docs.aws.amazon.com/rekognition/latest/dg/persons.html) · [Feature availability changes](https://docs.aws.amazon.com/rekognition/latest/dg/rekognition-availability-changes.html) · course slides (v49)

![Rekognition: images and stored video in, labels, moderation, text, faces, face search, celebrities out; moderation flow with MinConfidence threshold and optional A2I human review](diagrams/ml-02-rekognition.drawio.svg)

- Find **objects, people, text, scenes in images and videos using ML**. `[Certain]`
- **Facial analysis and facial search** to do **user verification**, people counting. `[Certain]` (facial analysis + face search in the docs)
- Create a database of "familiar faces" or compare against celebrities. `[Certain]`: the docs call this a **face collection**, "an index of faces that you own and manage", and list celebrity recognition.
- Use cases:

| Use case | Status (docs, 3 Dec 2026) |
|---|---|
| Labeling (objects, scenes, concepts) | available |
| Content moderation | available |
| Text detection | available |
| Face detection and analysis (gender, age range, emotions…) | available (docs wording: "gender, age, and emotions") |
| Face search and verification | available (collections) |
| Celebrity recognition | available |
| Pathing (ex: for sports game analysis) | **discontinued 31 Oct 2025** |

- **Also in the docs (not in the course):** Custom Labels (train on your own labels), PPE detection, Face Liveness, video segment detection (black frames, end credits). `[Certain]`

### Amazon Rekognition: Content Moderation

- Detect content that is **inappropriate, unwanted, or offensive** (images and videos). `[Certain]`
- Used in social media, broadcast media, advertising, and e-commerce situations to create a **safer user experience**. `[Likely]`
- **Set a minimum confidence threshold for items that will be flagged.** `[Certain]`: the API parameter is `MinConfidence`, range **0-100**; if you don't set it, Rekognition returns labels with confidence **≥ 50%**.
- **Flag sensitive content for manual review in Amazon Augmented AI (A2I).** `[Certain]`: A2I "is already integrated with Rekognition"; in the API it is `HumanLoopConfig`. The docs say humans typically review **1-5%** of the total volume.
- Help comply with regulations. `[Likely]`
- **Custom moderation adapters** (docs): train on your own annotated images and pass the adapter to `DetectModerationLabels`. `[Certain]`

> **Corrections to your notes (section 3)**
> - **Pathing is gone.** People Pathing was **discontinued on 31 Oct 2025**. Keep it for an old exam question, but don't claim it in an interview.
> - **Streaming Video and Bulk Image Analysis** are closed to new customers from **30 Apr 2026** (accounts that used them in the last 12 months keep access).
> - Typos: "to do use verification" → **user verification**; "age tange" → **age range**; "sport game" → **sports game**; "brodcast" → **broadcast**; "situation" → **situations**; "dafer" → **safer**.

## 4. Amazon Transcribe

Source: [What is Amazon Transcribe](https://docs.aws.amazon.com/transcribe/latest/dg/what-is.html) · [Redacting or identifying PII](https://docs.aws.amazon.com/transcribe/latest/dg/pii-redaction.html) · [Transcribe Medical](https://docs.aws.amazon.com/transcribe/latest/dg/transcribe-medical.html) · course slides (v49)

![Transcribe, Polly and Translate side by side: audio to text with PII redaction and language identification, text or SSML to speech with lexicons, text to another language](diagrams/ml-03-transcribe-polly-translate.drawio.svg)

- **Automatically convert speech to text.** `[Certain]`
- Uses a **deep learning process** called **automatic speech recognition (ASR)** to convert speech to text quickly and accurately. `[Certain]` ("an automatic speech recognition service that uses machine learning models")
- Two modes (docs): **real time (streaming)** or **batch** on media files in an S3 bucket. `[Certain]`
- **Automatically remove Personally Identifiable Information (PII) using Redaction.** `[Certain]`
  - Works for **batch and streaming**; with streaming you can also just **flag** PII without redacting it.
  - Docs warning: redaction does **not** meet HIPAA de-identification requirements.
- **Supports automatic Language Identification for multi-lingual audio.** `[Likely]` (course; the overview page I read doesn't name it)
- Also in the docs: language customization (custom vocabulary), content filtering, multi-channel audio, partitioning speech by speaker. **Transcribe Medical** = medical speech, **US English only**. `[Certain]`
- Use cases:
  - transcribe customer service calls
  - automate closed captioning and subtitling
  - generate metadata for media assets to create a fully searchable archive

> **Corrections to your notes (section 4)**
> - **"Refaction" → Redaction.** "Personal Identifiable Information" → **Personally Identifiable Information**.
> - "deep learing" → **deep learning**; "Support" → **Supports**.
> - Added: batch vs streaming, PII flag-only option on streaming, and the HIPAA warning.

## 5. Amazon Polly

Source: [What is Amazon Polly](https://docs.aws.amazon.com/polly/latest/dg/what-is.html) · [Managing lexicons](https://docs.aws.amazon.com/polly/latest/dg/managing-lexicons.html) · [SSML](https://docs.aws.amazon.com/polly/latest/dg/ssml.html) · [Supported SSML tags](https://docs.aws.amazon.com/polly/latest/dg/supportedtags.html) · course slides (v49)

(Diagram: [ml-03](diagrams/ml-03-transcribe-polly-translate.drawio.svg), middle panel.)

- **Turn text into lifelike speech using deep learning.** `[Certain]`
- Allowing you to create **applications that talk**.
- Voice engines (docs): **standard, neural, long-form, generative**. `[Certain]`

### Polly: Lexicon & SSML

- Customize the pronunciation of words with **Pronunciation lexicons** `[Certain]` (format: W3C **Pronunciation Lexicon Specification (PLS)**)
  - Stylized words: 5ur@j => "Suraj" (course example: St3ph4ne => "Stephane")
  - Acronyms: AWS => "Amazon Web Services"
- **Upload the lexicons and use them in the `SynthesizeSpeech` operation.** `[Certain]`: the lexicon is applied to the input text before synthesis starts.
- Generate speech from plain text or from documents marked up with **Speech Synthesis Markup Language (SSML)**, which enables more customization:

| SSML feature | Tag | Engine support (docs) |
|---|---|---|
| emphasizing specific words or phrases | `<emphasis>` | standard voices |
| using phonetic pronunciation | `<phoneme>` | standard, neural, long-form (generative: partial) |
| including breathing sounds | `<amazon:auto-breaths>` | standard voices |
| whispering | `<amazon:effect name="whispered">` | standard voices |
| using the Newscaster speaking style | `<amazon:domain name="news">` | **some neural voices only** |

> **Corrections to your notes (section 5)**
> - Not wrong, but incomplete: SSML effects are **not available on every voice engine**. Whisper / breaths / emphasis are standard-voice tags; Newscaster is neural-only. Unsupported tags on neural / long-form give an error. (Exam level: "SSML = whisper, breathe, emphasize, newscaster" is enough.)
> - Typos: "application" → **applications**; "incuding breathing sound" → **including breathing sounds**.

## 6. Amazon Translate

Source: [What is Amazon Translate](https://docs.aws.amazon.com/translate/latest/dg/what-is.html) · [Supported languages](https://docs.aws.amazon.com/translate/latest/dg/what-is-languages.html) · course slides (v49)

(Diagram: [ml-03](diagrams/ml-03-transcribe-polly-translate.drawio.svg), right panel.)

- Natural and accurate **language translation**. `[Certain]` ("high-quality translation on demand", using machine learning)
- Amazon Translate allows you to **localize content** such as websites and applications for **international users**, and to easily translate **large volumes of text** efficiently. `[Likely]`
- Docs: about **75 languages and variants**; integrates with S3, DynamoDB, Aurora, Redshift. `[Certain]`
- Custom terminology (keep brand and product names translated your way). `[Likely]` (not on the pages I read)

> **Corrections to your notes (section 6)**
> - "large volume" → **large volumes**. Nothing else wrong.

## 7. Amazon Lex and Amazon Connect

Source: [What is Amazon Lex (V1 guide, end-of-support notice)](https://docs.aws.amazon.com/lex/latest/dg/what-is.html) · [Migrating a bot to V2](https://docs.aws.amazon.com/lex/latest/dg/migrate.html) · [What is Amazon Connect](https://docs.aws.amazon.com/connect/latest/adminguide/what-is-amazon-connect.html) · course slides (v49)

![Phone call to Amazon Connect, call stream to Lex which recognizes the intent, Lex invokes Lambda, Lambda schedules the appointment in a CRM](diagrams/ml-04-lex-connect.drawio.svg)

**Amazon Lex** (same technology that powers Alexa) `[Certain]`: "the same conversational engine that powers Amazon Alexa"

- **Automatic Speech Recognition (ASR)** to convert speech to text. `[Certain]`
- **Natural Language Understanding (NLU)** to recognize the **intent** of text, callers. `[Certain]`
- Helps build **chatbots, call center bots** (voice and text). `[Certain]`
- **Lex V1 support ended 15 Sep 2025**; build new bots in **Lex V2**. `[Certain]`

**Amazon Connect**

- Receive calls, create contact flows, cloud-based **virtual contact center**. `[Certain]` (docs now say **"flows"**)
- Can integrate with other CRM systems or AWS. `[Likely]` (the course diagram: Connect → Lex → Lambda → CRM)
- No upfront payments, **80% cheaper than traditional contact center solutions**. `[Likely]`: "pay only for what you use" is in the docs `[Certain]`; the 80% figure is a course / marketing number.
- Docs: the product is now called **Amazon Connect Customer**. `[Certain]`

**Example flow (course):** customer phone call → **Connect** (call stream) → **Lex** (intent recognized: "schedule an appointment") → invokes **Lambda** → **CRM** (schedule).

> **Corrections to your notes (section 7)**
> - **Lex V1 is past end of support** (15 Sep 2025). Lex V2 is the current version.
> - **Connect renamed** to Amazon Connect Customer in the admin guide; "contact flows" → **flows**.
> - "80% cheaper **that**" → **than**; "contact flow" → **contact flows**; "CRM system" → **CRM systems**.
> - Added the course flow diagram (Connect → Lex → Lambda → CRM) that your notes didn't have.

## 8. Amazon Comprehend and Comprehend Medical

Source: [What is Amazon Comprehend](https://docs.aws.amazon.com/comprehend/latest/dg/what-is.html) · [Comprehend feature availability change](https://docs.aws.amazon.com/comprehend/latest/dg/comprehend-availability-change.html) · [What is Comprehend Medical](https://docs.aws.amazon.com/comprehend-medical/latest/dev/comprehendmedical-welcome.html) · course slides (v49)

![Comprehend: text in, language, entities, sentiment, syntax, topics and PII out; Comprehend Medical: documents from S3, real-time data from Data Firehose or Transcribe output, detects PHI in clinical text](diagrams/ml-05-comprehend.drawio.svg)

- For **Natural Language Processing (NLP)**. `[Certain]`
- **Fully managed and serverless** service. `[Likely]` (course; the docs page says pay-per-use, "no minimum fees or upfront commitments", not the word "serverless")
- Uses machine learning to find **insights and relationships in text**:

| Your note | Comprehend feature (docs) |
|---|---|
| language of the text | dominant language detection |
| extract key phrases, places, people, brands, or events | key phrases + entities |
| understand how positive or negative the text is | sentiment (+ targeted sentiment) |
| analyzes text using tokenization and parts of speech | syntax |
| automatically organizes a collection of text files by topic | **topic modeling: closed to new customers** |
| (added) find personal data | PII detection |
| (added) your own categories / entities | custom classification, custom entity recognition |

- Sample use cases:
  - analyze customer interactions (emails) to find what leads to a positive or negative experience
  - create and group articles by topics that Comprehend will uncover (topic modeling, see the status above)

### Amazon Comprehend Medical

- Amazon Comprehend Medical detects and returns useful information in **unstructured clinical text**: `[Certain]`
  - Physician's notes
  - Discharge summaries
  - Test results
  - Case notes
- **Uses NLP to detect Protected Health Information (PHI): `DetectPHI` API.** `[Likely]` (course; the welcome page says it detects PHI but doesn't name the API)
- Store your documents in **Amazon S3**, analyze real-time data with **Amazon Data Firehose** (course: Kinesis Data Firehose), or use **Amazon Transcribe** to transcribe patient narratives into text that can be analyzed by Amazon Comprehend Medical. `[Likely]`
- Docs (newer than the course): ontology linking to **ICD-10-CM, RxNorm, SNOMED CT**; **HIPAA eligible**; **English (US) only**; does not store your content. `[Certain]`

> **Corrections to your notes (section 8)**
> - **Topic modeling (and event detection) are closed to new customers.** AWS suggests Bedrock models instead. Old exam questions may still say "group articles by topic → Comprehend".
> - **Kinesis Data Firehose is now Amazon Data Firehose.** Your line also missed "with": "analyze real-time data **with** Firehose".
> - Typos: "negetive" → **negative**; "what to leads to" → **what leads to**; "comprehead" → **Comprehend**; "Comperhend" → **Comprehend**; "how positive or negetive the text of speech" → **the text is**.

## 9. Amazon SageMaker AI

Source: [What is Amazon SageMaker AI](https://docs.aws.amazon.com/sagemaker/latest/dg/whatis.html) · [Next generation of Amazon SageMaker (What's New, 3 Dec 2024)](https://aws.amazon.com/about-aws/whats-new/2024/12/next-generation-amazon-sagemaker) · course slides (v49)

![ML process: historical data with known scores is labeled, used to build, train and tune a model, the model is applied to new data and predicts "pass with 906"](diagrams/ml-06-sagemaker-ai.drawio.svg)

- **Fully managed service for developers / data scientists to build ML models.** `[Certain]` ("a fully managed machine learning (ML) service" to build, train and deploy models)
- Typically, it is difficult to do all the processes in one place + provision servers. SageMaker AI does both for you. `[Likely]`
- **Machine learning process (simplified): predicting your exam score** (course example, filled in):

| Step | Example |
|---|---|
| 1. Historical data | for past students: # years of experience in IT, # years with AWS, time spent on the course… |
| 2. Label | the score they got (670, 890, 934…) |
| 3. Build, train and tune | SageMaker AI trains a model on the labeled data |
| 4. ML model | the trained model |
| 5. Apply the model to new data | your own profile |
| 6. Prediction | "PASS WITH 906" |

- What SageMaker AI gives you (exam level): notebooks / Studio to **build**, managed **training and tuning** jobs, **endpoints** to deploy (inference), **Ground Truth** (labeling), **Canvas** (no-code), **JumpStart** (pre-built models), A2I (human review). `[Likely]` (feature names not on the overview page I read)
- **Name check:** on **3 Dec 2024**, Amazon SageMaker was **renamed Amazon SageMaker AI**. The API namespace, CLI commands, managed policies and CloudFormation resources keep the `sagemaker` name. The same day AWS launched the **"next generation of Amazon SageMaker"**, a unified platform for data, analytics and AI (Unified Studio, Lakehouse, Catalog); SageMaker AI is one part of it. `[Certain]`

> **Corrections to your notes (section 9)**
> - **Your SageMaker section stops at the example title.** The exam-score example is now filled in from the slides, plus what SageMaker AI actually provides.
> - Key idea you need: the other ML services are **pre-trained APIs**; SageMaker AI is for **your own** model.
> - Typos: "Amzon" → **Amazon**; "devlopers / data scientiests" → **developers / data scientists**; "(simplifies)" → **(simplified)**.

## 10. Amazon Kendra

Source: [What is Amazon Kendra](https://docs.aws.amazon.com/kendra/latest/dg/what-is-kendra.html) · [Index types](https://docs.aws.amazon.com/kendra/latest/dg/hiw-index-types.html) · [Kendra availability change](https://docs.aws.amazon.com/kendra/latest/dg/kendra-availability-change.html) · course slides (v49)

![Kendra indexes documents from S3, RDS, Google Drive, SharePoint, OneDrive and custom sources into an ML knowledge index; a user asks "Where is the IT support desk?" and gets "1st floor"](diagrams/ml-07-kendra.drawio.svg)

> **Status first:** **maintenance mode from 30 Jun 2026** (no new features; still supported with bug and security fixes), **closed to new customers from 30 Jul 2026**. AWS points new users to **Amazon Bedrock Knowledge Bases**. Kendra is **not on the SAA-C03 in-scope list**. `[Certain]`

- Fully managed **document search service** powered by Machine Learning. `[Likely]`
- Extract **answers** from within a document (text, PDF, HTML, PowerPoint, MS Word, FAQs…). `[Likely]`
- **Natural language search** capabilities. `[Likely]`
- Learn from user interactions / feedback to promote preferred results (**Incremental Learning**). `[Certain]` (listed for every index edition)
- Ability to **manually fine-tune search results** (importance of data, freshness, custom…). `[Certain]` (docs: relevance tuning)
- Data sources (course diagram): Amazon S3, Amazon RDS, Google Drive, MS SharePoint, MS OneDrive, 3rd party, custom. The index is built by **indexing** them.
- Docs: index editions **GenAI Enterprise** (best for RAG; usable as a retriever for Bedrock Knowledge Bases and Amazon Q Business), **Enterprise** (production), **Developer** (testing, not production). `[Certain]`

> **Corrections to your notes (section 10)**
> - **Kendra is in maintenance mode and closed to new customers** (see above). Learn the one-liner "ML-powered document search", then move on.
> - "import of data" → **importance of data** (the course word; it means how much weight a field gets).
> - Typos: "ansers" → **answers**; "manully" → **manually**; "MS Words" → **MS Word**.

## 11. Amazon Personalize

Source: [What is Amazon Personalize](https://docs.aws.amazon.com/personalize/latest/dg/what-is-personalize.html) · [SAA-C03 out-of-scope services](https://docs.aws.amazon.com/aws-certification/latest/solutions-architect-associate-03/saa-03-out-of-scope-services.html) · course slides (v49)

![Personalize reads bulk history from S3 and real-time events, trains and hosts the model, and serves a personalized API to websites, mobile apps, SMS and emails](diagrams/ml-08-personalize.drawio.svg)

> **Exam scope:** the SAA-C03 guide lists **Amazon Personalize as out of scope**. The course still teaches it. `[Certain]`

- **Fully managed ML service** to build apps with **real-time personalized recommendations**. `[Certain]`
- Example: personalized product recommendations / re-ranking, customized direct marketing
  - Example: user bought gardening tools, provide recommendations on the next one to buy
- Same technology used by **Amazon.com**. `[Likely]`
- Integrates into existing websites, applications, SMS, email marketing systems… `[Likely]`
- **Implement in days, not months** (you don't need to build, train, and deploy ML solutions). `[Likely]`
- Use cases: retail stores, media and entertainment…
- Data in (course diagram + docs): **bulk history from S3** (CSV) and **real-time events** from your users; item and user metadata can help. Out: **real-time recommendation API** and **batch** recommendations / user segments. `[Certain]`

> **Corrections to your notes (section 11)**
> - **Out of scope for SAA-C03** (exam guide). Keep the one-liner.
> - Typos: "Amzon" → **Amazon**; "build app" → **build apps**; "Impliment" → **Implement**; "retail store" → **retail stores**.

## 12. Amazon Textract

Source: [What is Amazon Textract](https://docs.aws.amazon.com/textract/latest/dg/what-is.html) · [Amazon Textract Core](https://docs.aws.amazon.com/textract/latest/dg/amazon-textract-core.html) · [Hard limits (formats, sizes)](https://docs.aws.amazon.com/textract/latest/dg/limits-document.html) · course slides (v49)

![Textract analyzes a scanned ID document and returns JSON fields; what it reads (text, handwriting, forms, tables, expense, ID, lending) and use cases](diagrams/ml-09-textract.drawio.svg)

- Automatically **extract text, handwriting, and data** from any scanned documents using AI and ML. `[Certain]` ("typed and handwritten text")
- Extract data from **forms and tables**. `[Certain]` (`AnalyzeDocument`: text, forms, tables, signatures, layout; plus Queries)
- Read and process any type of document (**PDFs, images**…). `[Certain]`: supported formats are **JPEG, PNG, PDF, TIFF**.
  - **Sync** = single-page documents (10 MB). **Async** = multi-page PDF / TIFF (up to **3,000 pages, 500 MB**). `[Certain]`
- Specialized APIs (docs): **AnalyzeExpense** (invoices, receipts), **AnalyzeID** (US driver's licenses, passports), **Analyze Lending** (mortgage packages). `[Certain]`
- Use cases:
  - Financial Services (e.g. invoices, financial reports)
  - Healthcare (e.g. medical records, insurance claims)
  - Public Sector (e.g. tax forms, ID documents, passports)

> **Corrections to your notes (section 12)**
> - Typos: "fors" → **forms**; "ducument" → **document**; "finacial" → **financial**; "insuarance" → **insurance**.
> - Added: the four supported formats and the sync / async limits.

## 13. AWS Machine Learning summary

Source: course slides (v49) summary slide · [SAA-C03 in-scope services](https://docs.aws.amazon.com/aws-certification/latest/solutions-architect-associate-03/saa-03-in-scope-services.html)

(Diagram: [ml-10](diagrams/ml-10-ml-summary.drawio.svg), at the top of [section 1](#1-which-service-when-exam-keywords).)

| Service | One line (your notes + course) | SAA-C03 |
|---|---|---|
| **Rekognition** | face detection, labeling, celebrity recognition | in scope |
| **Transcribe** | audio to text (ex: subtitles) | in scope |
| **Polly** | text to audio | in scope |
| **Translate** | translations | in scope |
| **Lex** | build conversational bots: chatbots | in scope |
| **Connect** | cloud contact center | not listed |
| **Comprehend** | natural language processing | in scope |
| **SageMaker AI** | machine learning for every developer and data scientist | in scope |
| **Kendra** | ML-powered search engine | not listed (maintenance mode) |
| **Personalize** | real-time personalized recommendations | **out of scope** |
| **Textract** | detect text and data in documents | in scope |

## 14. SAA exam traps

1. **Audio → text is Transcribe; text → audio is Polly.** Don't swap them.
2. **"Understands what the caller wants" = Lex** (intent), not Transcribe.
3. **Scanned forms / invoices / IDs = Textract**, not Rekognition and not Comprehend.
4. **Sentiment / entities of text = Comprehend.** Health records + PHI = **Comprehend Medical**.
5. **Human review of uncertain moderation results = Amazon Augmented AI (A2I)**; strictness = minimum confidence threshold.
6. **Custom model, your own data, data scientists = SageMaker AI.** "No ML expertise" = a pre-trained service.
7. **PII redaction in call transcripts = Transcribe**; PII in plain text = Comprehend; PHI in clinical text = Comprehend Medical.
8. **Pronunciation of names / acronyms = Polly lexicon; whisper / emphasis / newscaster = SSML.**
9. **Localize a website = Translate.**
10. **Cloud call center = Connect; Connect + Lex + Lambda = automated phone bot.**
11. **Out of scope:** Personalize (out-of-scope list), Kendra and Connect (not listed), Bedrock / Amazon Q (not listed). Know the one-liner only.
12. **Old names the exam may use:** Amazon SageMaker = SageMaker AI; Kinesis Data Firehose = Amazon Data Firehose.

## Corrections to your notes (all in one place)

1. **Rekognition Pathing:** discontinued **31 Oct 2025**. Streaming Video + Bulk Image Analysis closed to new customers **30 Apr 2026**.
2. **Rekognition moderation threshold:** `MinConfidence` 0-100, **default 50**; A2I = `HumanLoopConfig`.
3. **Transcribe:** "Refaction" → **Redaction**; "Personal Identifiable" → **Personally Identifiable**; redaction works in batch and streaming; not HIPAA de-identification.
4. **Polly SSML:** whisper / breaths / emphasis are standard-voice tags; Newscaster is on some neural voices only.
5. **Lex V1:** end of support **15 Sep 2025** → Lex V2.
6. **Connect:** renamed **Amazon Connect Customer** in the admin guide; "contact flows" → **flows**; "80% cheaper" is a course / marketing number.
7. **Comprehend:** topic modeling, event detection, prompt safety classification **closed to new customers**; "serverless" is the course word (docs: pay per use).
8. **Comprehend Medical:** Kinesis Data Firehose → **Amazon Data Firehose**; HIPAA eligible, US English only, ontology linking (ICD-10-CM, RxNorm, SNOMED CT).
9. **SageMaker:** renamed **SageMaker AI** on 3 Dec 2024; your section was nearly empty, now filled with the exam-score example and what SageMaker AI provides.
10. **Kendra:** maintenance mode **30 Jun 2026**, closed to new customers **30 Jul 2026**; "import of data" → **importance of data**.
11. **Personalize:** **out of scope** for SAA-C03 (exam guide).
12. **Textract:** formats JPEG, PNG, PDF, TIFF; sync 1 page / 10 MB, async up to 3,000 pages / 500 MB.
13. **Spelling:** use verification → user verification, age tange → age range, sport game → sports game, brodcast → broadcast, dafer → safer, deep learing → deep learning, incuding → including, negetive → negative, comprehead / Comperhend → Comprehend, Amzon → Amazon, devlopers / data scientiests → developers / data scientists, ansers → answers, (simplifies) → (simplified), manully → manually, MS Words → MS Word, Impliment → Implement, fors → forms, ducument → document, finacial → financial, insuarance → insurance, cheaper that → cheaper than.

## Interview questions

**1. A customer-support team wants to know why customers are unhappy. They have call recordings. Design it.**
<details><summary>Answer</summary>

Recordings land in S3 → **Transcribe** batch job (with **PII redaction** so card numbers never reach the transcript) → transcripts in S3 → **Comprehend** sentiment + key phrases → results queried with Athena and shown in QuickSight. If calls are in many languages, Transcribe's language identification, then **Translate** to English before Comprehend. Trigger each step with S3 events + Lambda (or Step Functions).
</details>

**2. When would you use SageMaker AI instead of Rekognition?**
<details><summary>Answer</summary>

Rekognition is a **pre-trained API**: faces, labels, text, moderation, no ML skills. If my labels are specific to my business, Rekognition **Custom Labels** may be enough. If I need a model on my own data for something Rekognition doesn't do (predict churn, forecast a score), I use **SageMaker AI**: build, train, tune and deploy my own model on managed infrastructure.
</details>

**3. A social media app must block offensive images but avoid false blocks. How?**
<details><summary>Answer</summary>

Rekognition **DetectModerationLabels** on each upload (S3 event → Lambda). Set **MinConfidence** (default 50) to balance strict vs loose. Send borderline results to **Amazon A2I** for human review (HumanLoopConfig); docs say humans usually review only 1-5%. If my content is unusual, train a **custom moderation adapter**.
</details>

**4. Build a phone bot that books appointments without agents.**
<details><summary>Answer</summary>

**Amazon Connect** takes the call and runs a flow → streams the audio to **Lex** (ASR + NLU) → Lex detects the "book appointment" intent and fills slots (date, time) → Lex invokes **Lambda** → Lambda writes to the CRM / database → Lex confirms (Polly-style voice). Fallback in the flow: transfer to a human agent.
</details>

**5. A bank receives scanned loan forms. Extract fields and check them.**
<details><summary>Answer</summary>

Upload to S3 → **Textract** async job (multi-page PDF; `AnalyzeDocument` with forms + tables, or **Analyze Lending** for mortgage packages) → JSON key-value pairs → Lambda validates and stores in DynamoDB / RDS → low-confidence fields go to **A2I** human review. Comprehend can classify free-text parts.
</details>

## From-memory drill

Say or type the answer before you open it.

**1. Name the 8 in-scope ML services for SAA-C03. Which is out of scope?**
<details><summary>Answer</summary>

Comprehend, Lex, Polly, Rekognition, SageMaker AI, Textract, Transcribe, Translate. Personalize is on the out-of-scope list; Kendra and Connect are on neither list.
</details>

**2. Rekognition: 7 course use cases. Which one is gone?**
<details><summary>Answer</summary>

Labeling, content moderation, text detection, face detection and analysis (gender, age range, emotions), face search and verification, celebrity recognition, pathing. Pathing (People Pathing) was discontinued 31 Oct 2025.
</details>

**3. Moderation: what controls how much is flagged, and who reviews it?**
<details><summary>Answer</summary>

Minimum confidence threshold (MinConfidence, 0-100, default 50). Amazon Augmented AI (A2I) for manual review.
</details>

**4. Transcribe: what does ASR mean, and what removes PII?**
<details><summary>Answer</summary>

Automatic speech recognition (deep learning). PII Redaction (batch and streaming; streaming can also just flag PII). Plus automatic language identification for multi-lingual audio.
</details>

**5. Polly: lexicon vs SSML.**
<details><summary>Answer</summary>

Lexicon = how to pronounce a word (stylized words, acronyms: AWS → "Amazon Web Services"), uploaded and used in SynthesizeSpeech. SSML = markup for emphasis, phonetic pronunciation, breathing, whispering, Newscaster style.
</details>

**6. Lex: the two technologies, and what Connect adds.**
<details><summary>Answer</summary>

ASR (speech → text) and NLU (recognize the intent). Same engine as Alexa. Connect = cloud virtual contact center: receives calls, runs (contact) flows, integrates with CRM / AWS, no upfront payment.
</details>

**7. Comprehend: five things it finds. Comprehend Medical: four document types and the PHI API.**
<details><summary>Answer</summary>

Language, key phrases / entities (places, people, brands, events), sentiment, syntax (tokenization, parts of speech), topics (closed to new customers), plus PII. Medical: physician's notes, discharge summaries, test results, case notes; DetectPHI.
</details>

**8. Draw the SageMaker AI exam-score example.**
<details><summary>Answer</summary>

Historical data (years in IT, years with AWS, time on course) + label (score) → build, train and tune → ML model → apply to new data → prediction (pass with 906).
</details>

**9. Kendra and Personalize in one line each, with their status.**
<details><summary>Answer</summary>

Kendra = ML-powered document search with natural-language answers, incremental learning, manual tuning; maintenance mode 30 Jun 2026, closed to new customers 30 Jul 2026. Personalize = real-time recommendations like Amazon.com, in days not months; out of SAA-C03 scope.
</details>

**10. Textract: what it reads, formats, and three industries.**
<details><summary>Answer</summary>

Text, handwriting, forms, tables (plus expense, ID, lending APIs). JPEG, PNG, PDF, TIFF. Financial services (invoices), healthcare (medical records, claims), public sector (tax forms, IDs, passports).
</details>

## 30-second spoken answer

"AWS gives pre-trained AI services, so you don't need ML skills for common tasks. Rekognition analyzes images and video: labels, faces, celebrities and unsafe content, with A2I for human review. Transcribe turns speech into text and can redact PII; Polly does the reverse, with lexicons and SSML. Translate localizes text. Comprehend does NLP like sentiment and entities, and Comprehend Medical finds PHI in clinical notes. Textract pulls text, forms and tables out of scanned documents. Lex builds chatbots with the same engine as Alexa, and Connect is the cloud contact center. When I need my own model on my own data, I use SageMaker AI to build, train and deploy it."
