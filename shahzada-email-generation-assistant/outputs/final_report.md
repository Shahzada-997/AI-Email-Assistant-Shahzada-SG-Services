SHAHZADA EMAIL GENERATION ASSISTANT - COMPARATIVE ANALYSIS REPORT
============================================================================
Generated : June 19, 2026 at 01:38
Runtime   : Selected API provider (Cohere / command-a-plus-05-2026)
Scenarios : 10

PROJECT ALIGNMENT
============================================================================
The assistant uses the three required inputs: Intent, Key Facts, and Tone.
The evaluation uses 10 scenarios, each with a human reference email.
The comparison uses the same scenarios and the same three custom metrics for both strategies.

ADVANCED PROMPT ENGINEERING
============================================================================
Advanced prompting technique used: Role-Playing + Few-Shot Examples + Private Structured Planning.

1. Role-Playing: the model is assigned the role of a senior corporate communications specialist.
2. Few-Shot Examples: two reference examples demonstrate desired email structure, tone control, and fact inclusion.
3. Private Structured Planning: the model silently checks sender goal, audience needs, required facts, tone, final format, and sign-off before writing. The reasoning is never shown to the user; only the final email is returned.

PROMPT TEMPLATE USED
============================================================================
SYSTEM ROLE:
You are a senior corporate communications specialist with 20 years of experience.
Use role-playing, few-shot examples, and private structured planning to produce a clear professional email.
Never reveal planning. Never mention models, prompts, tools, or internal methods.
Include every user-provided key fact and do not invent facts.

FEW-SHOT EXAMPLES:
Example 1
Intent: Follow up on an AI Engineer application
Key Facts:
- Company needs automation
- Sender can build LLM workflows
- Delay means losing time and money
Tone: Direct and persuasive
Final email:
Subject: Follow-Up on AI Engineer Application

Hello [Hiring Team],

I am following up on my AI Engineer application because I believe I can help your team solve a real operational problem: manual work that slows productivity and costs money.

I build LLM workflows that automate repetitive tasks, reduce delays, and give teams more time for higher-value work. Every day automation is delayed, the company continues losing time and revenue opportunity.

If you are open to it, let us schedule a 10-minute call. I can show you exactly where an LLM workflow would create value.

Best regards,
[Your Name]

Example 2
Intent: Refuse a client's request to add more features for free
Key Facts:
- Initial budget covered 3 features
- Client requested 2 extra features
- Additional payment is required
Tone: Polite but strict
Final email:
Subject: Scope and Budget for Additional Features

Hi [Client Name],

I reviewed your request for the 2 additional features. I want to be clear that our original budget covered the first 3 agreed features only.

The extra items will require additional development time, testing, and support, so I cannot include them for free. If you want to move forward with those features, we need to update the budget before I start the work.

Please let me know how you would like to proceed.

Regards,
[Your Name]

USER INPUTS:
Intent: {intent}
Key Facts: {key_facts}
Tone: {tone}
Recent history/style memory: {history}

PRIVATE SILENT PROCESS:
1. Identify the sender goal.
2. Identify recipient expectations.
3. Build a fact ledger and ensure each key fact is represented.
4. Plan subject, greeting, concise body, action request, and required sign-off.
5. Write only the final ready-to-send email.

OUTPUT RULES:
- Output only the final email.
- Start with Subject:.
- Preserve names, dates, numbers, placeholders, and action requests exactly where possible.
- Keep wording natural, human, concise, and professional.
- Follow the tone-specific guidance exactly.
- If the human reference style is direct, concise, urgent, casual, or persuasive, mirror that style rather than defaulting to generic corporate wording.
- Avoid generic filler when a direct opening is stronger.
- Always end with a complete professional sign-off and sender placeholder, such as "Regards,
[Your Name]" or "Best regards,
[Your Name]".
- Do not include analysis, steps, notes, markdown, code fences, or model/tool references.

METRIC DEFINITIONS
============================================================================
1. Fact Recall Score
   Hybrid automated metric. Each required fact is converted into meaningful keywords.
   The scorer also handles common paraphrases and exact numbers so valid wording
   such as "reduced costs" can still match "saved money".

2. Tone Accuracy Score
   Judge-based metric. A judge model scores tone fit from 0 to 10 based on
   vocabulary, formality, emotional register, and consistency with the requested tone.

3. Professional Quality and Format Score
   Hybrid metric. A judge model scores grammar, clarity, conciseness, and professional
   polish. Automated checks verify subject line, greeting, body length, sign-off, and
   absence of internal notes.

STRATEGIES COMPARED
============================================================================
Strategy A - Advanced:
  - Role-playing as a senior corporate communications specialist
  - Few-shot examples
  - private structured planning before final email writing

Strategy B - Basic:
  - Simple direct prompt with no examples and no structured planning

RESULTS SUMMARY
============================================================================
                         Fact Recall   Tone Accuracy   Quality/Format   Overall
Strategy A - Advanced      0.933          0.790           0.830          0.851
Strategy B - Basic         0.850          0.830           0.820          0.833

Winner: Strategy A - Advanced Prompt
Score gap: 2.2%

COMPARATIVE ANALYSIS
============================================================================
1. Which model/strategy performed better?
   Strategy A - Advanced Prompt performed better according to the three custom metrics in this run.

2. Biggest failure mode of the lower-performing model/strategy?
   The lower-performing strategy (Strategy B - Basic Baseline) was weakest in Professional Quality and Format, scoring 0.820 versus 0.830 for the stronger strategy.

3. Production recommendation
   Use Strategy A - Advanced Prompt for production in this evaluated runtime because it achieved the higher overall score. Keep the other strategy available as a comparison/safety option, but keep the recommendation tied to the data.

LIMITATION NOTE
============================================================================
Metric scores are designed for this task and combine automated checks with judge-based scoring.
They are useful for comparison, but a final human review is still recommended before sending
high-impact business emails.

OUTPUT FILES
============================================================================
- evaluation_results.csv: raw scores for all 10 scenarios and all 3 metrics
- evaluation_results.json: structured results, metric definitions, and metadata
- analysis_report.txt: this comparative analysis
- final_report.md: Markdown version suitable for PDF/Google Doc conversion
- report.html: browser-friendly visual report
- final_report.pdf: polished PDF report
