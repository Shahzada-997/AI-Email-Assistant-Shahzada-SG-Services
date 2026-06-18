"""
Evaluation scenarios for Shahzada Email Generation Assistant.

These 10 scenarios are intentionally realistic and varied. Each case includes
exactly the four items required by the assessment: Intent, Key Facts, Tone, and
Human Reference Email.
"""

SCENARIOS = [
    {
        "id": 1,
        "name": "AI Engineer Application Follow-Up",
        "intent": "Follow up on AI Engineer application.",
        "key_facts": (
            "- SG Services needs automation.\n"
            "- I can build LLM workflows.\n"
            "- Delay means losing money."
        ),
        "tone": "Direct and persuasive",
        "reference_email": (
            "Subject: Follow-Up on AI Engineer Application\n\n"
            "Hello SG Services Hiring Team,\n\n"
            "I am following up on my AI Engineer application. Look, I know you guys get a lot of CVs every day, "
            "but right now your team is probably doing a lot of manual tasks that are basically killing your productivity. "
            "I can automate your entire workflow using LLM. Every day you wait to implement this, the company is technically "
            "losing time and money. Let's just sit for a 10-minute call and I will show you exactly how to fix this. "
            "Let me know when you are free.\n\n"
            "Best regards,\n[Your Name]"
        ),
    },
    {
        "id": 2,
        "name": "Internal AI Tool Proposal",
        "intent": "Proposing an internal AI tool to the manager.",
        "key_facts": (
            "- HR takes hours to screen CVs.\n"
            "- AI can do it in 2 seconds.\n"
            "- Boosts productivity."
        ),
        "tone": "Brainstorming and slightly manipulative",
        "reference_email": (
            "Subject: Idea for Automating CV Screening\n\n"
            "Hi Manager,\n\n"
            "I was just thinking about our current workload. Honestly, screening hundreds of CVs manually is a huge waste "
            "of your energy. Human brain is not meant for this repetitive work. Why don't we build a small AI tool? It will scan "
            "the CVs and give you the top 5 candidates in literally 2 seconds. You will get 90% of your time back to do actual "
            "important work. Think about it, it's a massive productivity hack. Give me a green signal and I will start coding this today.\n\n"
            "Best,\n[Your Name]"
        ),
    },
    {
        "id": 3,
        "name": "Lead Generation AI Pitch",
        "intent": "Pitching a lead generation AI to potential clients.",
        "key_facts": (
            "- Competitors are stealing clients using AI.\n"
            "- Our AI finds leads automatically.\n"
            "- 10 min demo."
        ),
        "tone": "Urgent and FOMO (Fear of missing out)",
        "reference_email": (
            "Subject: Do Not Let Competitors Win Your Next Clients\n\n"
            "Hi there,\n\n"
            "I will be very straightforward with you. Your competitors are literally stealing your potential clients right now "
            "because they are using AI for lead generation, while you are still relying on old manual methods. We at SG Services "
            "have built a system that finds the exact target clients automatically. If you ignore this, it's basically your loss "
            "in the market. Give me just 10 minutes tomorrow, I will show you the magic directly. You won't regret it.\n\n"
            "Regards,\n[Your Name]"
        ),
    },
    {
        "id": 4,
        "name": "Project Deadline Extension",
        "intent": "Asking for an extension on a project deadline.",
        "key_facts": (
            "- API is giving 503 errors.\n"
            "- Need 2 more days to fix the bugs."
        ),
        "tone": "Professional but slightly stressed",
        "reference_email": (
            "Subject: Request for 2-Day Deadline Extension\n\n"
            "Hello manager,\n\n"
            "I need to tell you something urgent. Actually, the main API is continuously throwing 503 errors from morning and "
            "nothing is working properly. I am trying my best to fix it, but I will definitely need 2 more days to clear all the bugs. "
            "If we push this broken code now, clients will face huge issues. So please extend the deadline to Wednesday.\n\n"
            "Regards,\n[Your Name]"
        ),
    },
    {
        "id": 5,
        "name": "Server Crash Complaint",
        "intent": "Complaining about a server crash to the hosting provider.",
        "key_facts": (
            "- Server down for 3 hours.\n"
            "- Losing users.\n"
            "- Need immediate fix."
        ),
        "tone": "Frustrated and urgent",
        "reference_email": (
            "Subject: Immediate Action Required - Server Down for 3 Hours\n\n"
            "Hi support team,\n\n"
            "What is actually going on? My server has been completely down for the last 3 hours. I am losing real users and money "
            "every single minute because of your service. I already opened a ticket but nobody is replying. Is anyone even looking "
            "into this? I need this fixed right now, otherwise I am shifting to another provider today.\n\n"
            "Regards,\n[Your Name]"
        ),
    },
    {
        "id": 6,
        "name": "Out-of-Scope Client Request",
        "intent": "Refusing a client's request to add more features for free.",
        "key_facts": (
            "- Initial budget was for 3 features.\n"
            "- Client asking for 2 extra.\n"
            "- Need more payment."
        ),
        "tone": "Polite but strict",
        "reference_email": (
            "Subject: Scope and Budget for Additional Features\n\n"
            "Hi client,\n\n"
            "I saw your message about the new features. But see, when we agreed on the budget, it was strictly for the first 3 features "
            "only. Now you are asking for 2 more complex things. It takes a lot of time and brainpower to code these. I cannot do this "
            "for free, it's not logical at all. If you really need them, we have to increase the budget. Let me know what you want to do.\n\n"
            "Regards,\n[Your Name]"
        ),
    },
    {
        "id": 7,
        "name": "App Bug Apology",
        "intent": "Apologizing to a user for a bug in the app.",
        "key_facts": (
            "- Login button was not working yesterday.\n"
            "- It is fixed now.\n"
            "- Added 10 free credits."
        ),
        "tone": "Apologetic and friendly",
        "reference_email": (
            "Subject: Sorry About Yesterday's Login Issue\n\n"
            "Hello user,\n\n"
            "I am really sorry for the hassle you faced yesterday. Actually, there was a hidden bug in our code and the login button "
            "just stopped working. I know it was super annoying. But the good news is, I personally sat down and fixed it completely. "
            "It is working perfectly now. To make up for your lost time, I added 10 free credits to your account. Enjoy!\n\n"
            "Best,\n[Your Name]"
        ),
    },
    {
        "id": 8,
        "name": "Senior Developer Help Request",
        "intent": "Asking a senior developer for help with a complex bug.",
        "key_facts": (
            "- Stuck on an API integration for 5 hours.\n"
            "- Read docs but still failing."
        ),
        "tone": "Respectful and seeking help",
        "reference_email": (
            "Subject: Need 5 Minutes of Help With API Integration\n\n"
            "Hi brother,\n\n"
            "I am stuck in a huge problem. I have been trying to integrate this new API for the last 5 hours and nothing is working. "
            "I read the whole documentation and tried all the methods, but it keeps giving authentication errors. My brain is totally "
            "fried right now. Can you please give me just 5 minutes and see what I am doing wrong? It would be a huge help.\n\n"
            "Thanks,\n[Your Name]"
        ),
    },
    {
        "id": 9,
        "name": "Early Task Completion Update",
        "intent": "Updating the team about finishing a task early.",
        "key_facts": (
            "- Database migration is 100% complete.\n"
            "- No errors found.\n"
            "- Taking the rest of the day off."
        ),
        "tone": "Happy and casual",
        "reference_email": (
            "Subject: Database Migration Completed Successfully\n\n"
            "Hello team,\n\n"
            "Good news! I just finished the whole database migration and tested everything. There are zero errors and it's working "
            "super smooth. Since I finished the whole week's task early, I am going to log off for the rest of the day and take some rest. "
            "If anything urgent comes up, just call my phone. See you guys tomorrow!\n\n"
            "Best,\n[Your Name]"
        ),
    },
    {
        "id": 10,
        "name": "Performance Review Raise Request",
        "intent": "Asking for a raise during performance review.",
        "key_facts": (
            "- Handled 3 major projects alone.\n"
            "- Saved company money by optimizing servers."
        ),
        "tone": "Confident and logical",
        "reference_email": (
            "Subject: Salary Discussion During Performance Review\n\n"
            "Hi manager,\n\n"
            "As we are doing the performance review, I want to talk about my salary. In the last 6 months, I handled 3 major projects "
            "completely alone without any issues. Also, remember I optimized our servers? That alone is saving the company a lot of money "
            "every month. Based on the real value I am bringing to the company, I think I deserve a solid raise now. Let's discuss this openly.\n\n"
            "Regards,\n[Your Name]"
        ),
    },
]
