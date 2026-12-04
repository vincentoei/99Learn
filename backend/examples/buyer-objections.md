# Saved real Quiz: buyer-objections

Original generation record: https://github.com/vincentoei/99Learn/blob/feat/issue-7-evaluation-evidence/docs/evaluation/runs/live-2026-12-04/buyer-objections.json

Retained unchanged. Playback makes no paid call. Model review is fallible. See [personal owner review and known findings](../../docs/evaluation/owner-review.md). These are evaluation samples, not an endorsement of content quality.

Topic: Handling buyer objections in property sales
Difficulty: easy; count: 5
Generated: 2026-12-04T05:23:34.993175Z

## Context and actual model/settings

```json
{
  "context": {
    "in_domain": true,
    "location_dependent": false,
    "geography": null,
    "temporal_scope": "timeless",
    "requested_period": null,
    "topic": "Handling buyer objections in property sales",
    "refinement": ""
  },
  "metadata": {
    "generated_at": "2026-12-04T05:23:34.993175Z",
    "elapsed_ms": 17092,
    "deadline_seconds": 90.0,
    "search_engine": "exa",
    "calls": [
      {
        "stage": "scope",
        "requested_model": "openai/gpt-5.4-mini",
        "actual_model": "openai/gpt-5.4-mini",
        "provider": "OpenAI",
        "max_tokens": 700,
        "temperature": null,
        "reasoning_effort": "low",
        "elapsed_ms": 2331,
        "status": "complete",
        "usage": {
          "prompt_tokens": 272,
          "completion_tokens": 87,
          "total_tokens": 359,
          "cost": 0.0005955
        }
      },
      {
        "stage": "research",
        "requested_model": "openai/gpt-5.4-mini",
        "actual_model": "openai/gpt-5.4-mini",
        "provider": "OpenAI",
        "max_tokens": 1500,
        "temperature": null,
        "reasoning_effort": "low",
        "elapsed_ms": 4018,
        "status": "complete",
        "usage": {
          "prompt_tokens": 2530,
          "completion_tokens": 512,
          "total_tokens": 3042,
          "cost": 0.0112015
        }
      },
      {
        "stage": "generation",
        "requested_model": "openai/gpt-5.4-mini",
        "actual_model": "openai/gpt-5.4-mini",
        "provider": "OpenAI",
        "max_tokens": 6500,
        "temperature": null,
        "reasoning_effort": "low",
        "elapsed_ms": 5653,
        "status": "complete",
        "usage": {
          "prompt_tokens": 2843,
          "completion_tokens": 893,
          "total_tokens": 3736,
          "cost": 0.00615075
        }
      },
      {
        "stage": "review",
        "requested_model": "openai/gpt-5.4-mini",
        "actual_model": "openai/gpt-5.4-mini",
        "provider": "OpenAI",
        "max_tokens": 4000,
        "temperature": null,
        "reasoning_effort": "low",
        "elapsed_ms": 5085,
        "status": "complete",
        "usage": {
          "prompt_tokens": 5353,
          "completion_tokens": 922,
          "total_tokens": 6275,
          "cost": 0.00816375
        }
      }
    ],
    "review_notice": "Model review is fallible and does not guarantee correctness."
  }
}
```

## q1: According to the objection-handling sequence, what is the step immediately after clarifying the buyer’s concern?

- A. Close
- B. Respond
- C. Isolate
- D. Acknowledge

Correct: C

The sequence is Acknowledge, Clarify, Isolate, Respond, Close. So after Clarify comes Isolate.

Evidence: s-5010d1b7bb9c699d / p-c3f28dcd7dd909bb

> ## One sequence. Thirty objections.
>
> Learn the sequence once, and every objection in the playbook — buyer, seller, or prospecting — runs through the same five steps.
>
> | Step | Action | Example |
> | --- | --- | --- |
> | Acknowledge | Lower resistance without automatically agreeing. | “That makes sense.” |
> | Clarify | Discover what the words mean to this person. | “When you say you want to wait, what specifically are you waiting for?” |
> | Isolate | Confirm whether this is the real and only concern. | “Other than that, is anything else holding you back?” |
> | Respond | Answer the actual concern concisely — a fact, option, comparison, or question, not a lecture. | Keep it brief and relevant to what was actually said. |
> | Close | Ask for one clear, appropriate next step. | “Would Tuesday at 5:00 or Wednesday at 6:30 work better?” |
>
> An objection is not automatically rejection. It usually reveals an unanswered question, an unreduced risk, an undemonstrated value, a missing decision-maker, or an unsaid truth.
>
> Weak agents hear resistance and start defending themselves. Strong agents get curious.
>
> Skipping Clarify means you may solve the wrong problem. Skipping Isolate means you may discover three more objections after you respond. Skipping Close means the conversation ends without a defined next step.

## q2: Which set lists the four broad categories that most buyer objections fall into?

- A. Marketing, financing, staffing, and timing
- B. Financial concerns, timing and logistics, risk or commitment aversion, and the property itself
- C. Price cuts, escrow delays, contract disputes, and repairs
- D. Location, style, school district, and closing costs

Correct: B

The passage explicitly names four categories: financial concerns, timing and logistics, risk or commitment aversion, and the property itself.

Evidence: s-75b68dacea21525c / p-471e1116bb639fd1

> ## How to approach buyer objections
>
> Think about tone. Your reflexive reaction to a buyer’s objection might be to get defensive and tell them, in so many words, that they’re wrong. This is not the right way to handle objections and could strengthen their resistance.
>
> First, let them talk — and listen to what they’re saying. You’ll likely realize they’re making one of a few common objections, whether it’s anxiety about money, the market, the home search process or the commitment to buying a home.
>
> Before you tackle their specific objection, make sure you’ve heard them. Repeat what they’ve told you to signal they’ve been heard and understood. If you don’t quite understand their objection, ask follow-up questions until you do.
>
> While you’re listening, maintain open, empathetic body language. Don’t frown or cross your arms. Verbally acknowledge what they tell you, and keep a nonjudgmental, receptive posture.
>
> ## The 4 most common objections
>
> Now, about those buyer objections. Almost all buyer objections will fall into four categories:
>
> - Financial concerns
> - Timing and logistics
> - Risk or commitment aversion
> - The property itself
>
> Let’s touch on these objections and how to overcome them.
>
> ### 1. Financial concerns
>
> This category can include concerns about their credit rating or ability to qualify for a mortgage, as well as worries about their financial stability, the price of the homes they’ve targeted or the size of their down payment.
>
> Point out ways to ease their financial burden. Options like credit repair, no-down-payment mortgage programs or even a simple explanatio

## q3: When a client is unsure whether to trust the person helping them, what advice is given about the response style?

- A. Use evasive language to keep the discussion moving
- B. Argue immediately so the client sees confidence
- C. Stay nonjudgmental, listen first, and signal that the client has been heard
- D. Change the subject to financing details right away

Correct: C

The passage says to let them talk, listen first, repeat what they told you so they feel heard, and maintain an open, empathetic, nonjudgmental posture.

Evidence: s-75b68dacea21525c / p-471e1116bb639fd1

> ## How to approach buyer objections
>
> Think about tone. Your reflexive reaction to a buyer’s objection might be to get defensive and tell them, in so many words, that they’re wrong. This is not the right way to handle objections and could strengthen their resistance.
>
> First, let them talk — and listen to what they’re saying. You’ll likely realize they’re making one of a few common objections, whether it’s anxiety about money, the market, the home search process or the commitment to buying a home.
>
> Before you tackle their specific objection, make sure you’ve heard them. Repeat what they’ve told you to signal they’ve been heard and understood. If you don’t quite understand their objection, ask follow-up questions until you do.
>
> While you’re listening, maintain open, empathetic body language. Don’t frown or cross your arms. Verbally acknowledge what they tell you, and keep a nonjudgmental, receptive posture.
>
> ## The 4 most common objections
>
> Now, about those buyer objections. Almost all buyer objections will fall into four categories:
>
> - Financial concerns
> - Timing and logistics
> - Risk or commitment aversion
> - The property itself
>
> Let’s touch on these objections and how to overcome them.
>
> ### 1. Financial concerns
>
> This category can include concerns about their credit rating or ability to qualify for a mortgage, as well as worries about their financial stability, the price of the homes they’ve targeted or the size of their down payment.
>
> Point out ways to ease their financial burden. Options like credit repair, no-down-payment mortgage programs or even a simple explanatio

## q4: In the guidance on objections, why is it recommended to be honest and transparent rather than evasive?

- A. It helps avoid confusion and builds trust
- B. It guarantees the buyer will accept the first offer
- C. It eliminates the need for follow-up questions
- D. It replaces the need for any proof or facts

Correct: A

The passage states that honesty and transparency build trust, while evasive tactics or confusing information should be avoided.

Evidence: s-4a4868f4745c103b / p-546f96752bb4f5da

> By being honest and transparent with your responses, you build trust. Avoid evasive tactics or information that may cause confusion. Instead, provide proof points, such as supporting facts and figures to help clients process information. ... For example, a

## q5: If a buyer asks, “I’m looking for the listing agent,” what is the main distinction the response is meant to clarify?

- A. The listing agent represents the seller, while the buyer’s agent represents the buyer’s interests
- B. Both agents always represent the same side in a deal
- C. The listing agent is always more knowledgeable about financing
- D. The buyer’s agent is only needed after closing

Correct: A

The passage explains that the seller’s agent works to get the highest price for the seller, whereas the buyer’s agent works to get the best deal for the buyer.

Evidence: s-e05690094455eebb / p-b02c6f99d6225674

> To be clear about my role, StreetEasy referred you to me because I’m an Expert buyer’s agent and have done deals in this [building/neighborhood/property type].
>
> The seller’s agent may have a lot of information about the property, but keep in mind that their job is to get the highest price for the seller, whereas mine is to get the best deal for you.

## Retained Sources (excerpts, not full articles)

```json
[
  {
    "id": "s-75b68dacea21525c",
    "url": "https://www.inman.com/2024/02/19/4-common-buyer-objections-and-how-to-resolve-them/",
    "title": "4 Common Buyer Objections And How To Resolve Them | Inman Real Estate News",
    "retrieved_at": "2026-12-04T05:23:24.250948Z",
    "publication_date": null,
    "passages": [
      {
        "id": "p-471e1116bb639fd1",
        "text": "## How to approach buyer objections \n\nThink about tone. Your reflexive reaction to a buyer\u2019s objection might be to get defensive and tell them, in so many words, that they\u2019re wrong. This is not the right way to handle objections and could strengthen their resistance.\n\nFirst, let them talk \u2014 and listen to what they\u2019re saying. You\u2019ll likely realize they\u2019re making one of a few common objections, whether it\u2019s anxiety about money, the market, the home search process or the commitment to buying a home. \n\nBefore you tackle their specific objection, make sure you\u2019ve heard them. Repeat what they\u2019ve told you to signal they\u2019ve been heard and understood. If you don\u2019t quite understand their objection, ask follow-up questions until you do.\n\nWhile you\u2019re listening, maintain open, empathetic body language. Don\u2019t frown or cross your arms. Verbally acknowledge what they tell you, and keep a nonjudgmental, receptive posture.\n\n## The 4 most common objections\n\nNow, about those buyer objections. Almost all buyer objections will fall into four categories: \n\n- Financial concerns\n- Timing and logistics \n- Risk or commitment aversion\n- The property itself\n\nLet\u2019s touch on these objections and how to overcome them. \n\n### 1. Financial concerns\n\nThis category can include concerns about their credit rating or ability to qualify for a mortgage, as well as worries about their financial stability, the price of the homes they\u2019ve targeted or the size of their down payment. \n\nPoint out ways to ease their financial burden. Options like credit repair, no-down-payment mortgage programs or even a simple explanatio"
      }
    ],
    "context": {
      "source_id": "s-75b68dacea21525c",
      "publisher": "Inman Real Estate News",
      "authority": "industry",
      "suitability_note": "Industry guidance on buyer objection handling; suitable for sales-skills advice and common objection framing.",
      "geography": null,
      "segment": null,
      "metric": null,
      "reporting_period": null
    }
  },
  {
    "id": "s-4a4868f4745c103b",
    "url": "https://weichertfranchise.com/blog/how-to-flip-the-script-on-sales-objections/",
    "title": "Real Estate: Overcoming Sales Objections",
    "retrieved_at": "2026-12-04T05:23:24.250948Z",
    "publication_date": null,
    "passages": [
      {
        "id": "p-546f96752bb4f5da",
        "text": "By being honest and transparent with your responses, you build trust. Avoid evasive tactics or information that may cause confusion. Instead, provide proof points, such as supporting facts and figures to help clients process information. ... For example, a"
      }
    ],
    "context": {
      "source_id": "s-4a4868f4745c103b",
      "publisher": "Weichert Franchise",
      "authority": "industry",
      "suitability_note": "Industry sales guidance; suitable for general objection-response principles such as transparency and trust-building.",
      "geography": null,
      "segment": null,
      "metric": null,
      "reporting_period": null
    }
  },
  {
    "id": "s-a4996d87a61f11ab",
    "url": "https://www.jamilacademy.com/blog/buyer-consultation-script",
    "title": "Buyer Consultation Script 2026 | Win Every Buyer Meeting",
    "retrieved_at": "2026-12-04T05:23:24.250948Z",
    "publication_date": null,
    "passages": [
      {
        "id": "p-3a6a5012a56a9fb2",
        "text": "## Top buyer objections (and how to handle them)\n\nQuick Answer\n\nThe five most common buyer consultation objections are: \"I just want to look first,\" \"Can I sign after I find a house,\" \"Your fee is too high,\" \"Can't I just call the listing agent directly,\" and \"Let me think about it.\" Each has a clean response that reframes the objection as a question to be answered, not a wall to push against.\n\nEvery objection is a question in disguise. The buyer isn't fighting you \u2014 they're trying to make sense of something new. Here are the five most common and exactly what to say to each.\n\nObjection #1\n\n\"I just want to look at a few homes first.\"\n\nResponse:\"I get it \u2014 and that's exactly why we do this meeting before any showings. Looking at homes without representation now just means I can't legally walk you through one. We can sign a short-term agreement for the next two weeks if you want a low-commitment way to start. After that we'll know if it's a fit.\"\n\nObjection #2\n\n\"Can I just sign once I find the house I want?\"\n\nResponse:\"Unfortunately no \u2014 NAR rules require the agreement before any showing. But here's the upside: signing now means I represent only you. Without it, I can't advocate for your interests in negotiation. You'd be on your own with a listing agent who legally represents the seller.\"\n\nObjection #3\n\n\"Your fee is too high \u2014 another agent quoted me less.\"\n\nResponse:\"Fair. Here's what my fee buys you: [list specific deliverables \u2014 inspection negotiation, contractor referrals, off-market access, X market-data tools, X negotiation system]. If the cheaper agent has all of that,"
      }
    ],
    "context": null
  },
  {
    "id": "s-e05690094455eebb",
    "url": "https://www.zillowstatic.com/bedrock/app/uploads/sites/29/2024/08/Responding-to-Common-Objections-08272024.pdf",
    "title": "Responding to Common Objections",
    "retrieved_at": "2026-12-04T05:23:24.250948Z",
    "publication_date": null,
    "passages": [
      {
        "id": "p-1b4d2df3a429fadc",
        "text": "### \u201cAre you the listing agent? I\u2019m looking for the listing agent.\u201d"
      },
      {
        "id": "p-b02c6f99d6225674",
        "text": "To be clear about my role, StreetEasy referred you to me because I\u2019m an Expert buyer\u2019s agent and have done deals in this [building/neighborhood/property type].\n\nThe seller\u2019s agent may have a lot of information about the property, but keep in mind that their job is to get the highest price for the seller, whereas mine is to get the best deal for you."
      },
      {
        "id": "p-b40cc1461e333ffd",
        "text": "They aren\u2019t clear on the difference between the seller\u2019s agent and the buyer\u2019s agent They don\u2019t want to bother their agent to ask a question, or their agent isn\u2019t very responsive or attentive They\u2019ve only spoken with a listing agent or saw an apartment with an agent a while ago, and because of that, they think they\u2019re working with that person They aren\u2019t 100% satisfied with the service their current agent has provided and are therefore open to a new agent relationship Unlike you, their agent hasn\u2019t been handling all"
      }
    ],
    "context": {
      "source_id": "s-e05690094455eebb",
      "publisher": "Zillow",
      "authority": "industry",
      "suitability_note": "Industry buyer-agent guidance; suitable for clarifying buyer-vs-listing-agent roles in objection handling.",
      "geography": null,
      "segment": null,
      "metric": null,
      "reporting_period": null
    }
  },
  {
    "id": "s-5010d1b7bb9c699d",
    "url": "https://njtoprealestateteam.com/objections/",
    "title": "The Objection Handling Playbook | Unify Real Estate",
    "retrieved_at": "2026-12-04T05:23:24.250948Z",
    "publication_date": null,
    "passages": [
      {
        "id": "p-c3f28dcd7dd909bb",
        "text": "## One sequence. Thirty objections.\n\nLearn the sequence once, and every objection in the playbook \u2014 buyer, seller, or prospecting \u2014 runs through the same five steps.\n\n| Step | Action | Example |\n| --- | --- | --- |\n| Acknowledge | Lower resistance without automatically agreeing. | \u201cThat makes sense.\u201d |\n| Clarify | Discover what the words mean to this person. | \u201cWhen you say you want to wait, what specifically are you waiting for?\u201d |\n| Isolate | Confirm whether this is the real and only concern. | \u201cOther than that, is anything else holding you back?\u201d |\n| Respond | Answer the actual concern concisely \u2014 a fact, option, comparison, or question, not a lecture. | Keep it brief and relevant to what was actually said. |\n| Close | Ask for one clear, appropriate next step. | \u201cWould Tuesday at 5:00 or Wednesday at 6:30 work better?\u201d |\n\nAn objection is not automatically rejection. It usually reveals an unanswered question, an unreduced risk, an undemonstrated value, a missing decision-maker, or an unsaid truth.\n\nWeak agents hear resistance and start defending themselves. Strong agents get curious.\n\nSkipping Clarify means you may solve the wrong problem. Skipping Isolate means you may discover three more objections after you respond. Skipping Close means the conversation ends without a defined next step."
      }
    ],
    "context": {
      "source_id": "s-5010d1b7bb9c699d",
      "publisher": "Unify Real Estate",
      "authority": "industry",
      "suitability_note": "Industry playbook describing an objection-handling sequence; suitable for procedural steps in sales conversations.",
      "geography": null,
      "segment": null,
      "metric": null,
      "reporting_period": null
    }
  }
]
```
