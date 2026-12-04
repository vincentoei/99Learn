# Saved real Quiz: professional-skills

Original generation record: https://github.com/vincentoei/99Learn/blob/feat/issue-7-evaluation-evidence/docs/evaluation/remediation/editorial-revisions.json

Saved record; inspect its provenance for the original model generation and any disclosed editorial changes. Playback makes no paid call. Model review is fallible. See [personal owner review and findings](../../docs/evaluation/remediation/editorial-review.md). These are evaluation samples, not a guarantee of content quality.

Topic: Property valuation fundamentals: comparable sales, location and condition
Difficulty: easy; count: 5
Generated: 2026-12-04T05:52:39.714551Z

## Context and actual model/settings

```json
{
  "context": {
    "in_domain": true,
    "location_dependent": false,
    "geography": null,
    "temporal_scope": "timeless",
    "requested_period": null,
    "topic": "Property valuation fundamentals: comparable sales, location and condition",
    "refinement": ""
  },
  "metadata": {
    "generated_at": "2026-12-04T05:52:39.714551Z",
    "elapsed_ms": 41146,
    "deadline_seconds": 90.0,
    "search_engine": "exa",
    "calls": [
      {
        "stage": "research",
        "requested_model": "openai/gpt-5.4-mini",
        "actual_model": "openai/gpt-5.4-mini",
        "provider": "OpenAI",
        "max_tokens": 1500,
        "temperature": null,
        "reasoning_effort": "low",
        "elapsed_ms": 6044,
        "status": "complete",
        "usage": {
          "prompt_tokens": 2376,
          "completion_tokens": 763,
          "total_tokens": 3139,
          "cost": 0.0122155
        }
      },
      {
        "stage": "generation",
        "requested_model": "openai/gpt-5.4-mini",
        "actual_model": "openai/gpt-5.4-mini",
        "provider": "OpenAI",
        "max_tokens": 6500,
        "temperature": null,
        "reasoning_effort": "medium",
        "elapsed_ms": 17606,
        "status": "complete",
        "usage": {
          "prompt_tokens": 3361,
          "completion_tokens": 3253,
          "total_tokens": 6614,
          "cost": 0.01715925
        }
      },
      {
        "stage": "review",
        "requested_model": "openai/gpt-5.4-mini",
        "actual_model": "openai/gpt-5.4-mini",
        "provider": "OpenAI",
        "max_tokens": 4000,
        "temperature": null,
        "reasoning_effort": "medium",
        "elapsed_ms": 17493,
        "status": "complete",
        "usage": {
          "prompt_tokens": 5844,
          "completion_tokens": 2796,
          "total_tokens": 8640,
          "cost": 0.016965
        }
      }
    ],
    "review_notice": "This saved Quiz includes disclosed Codex editorial revisions after Vincent\u2019s review. The original model verdict does not approve those edits; see the linked revision record and personal review. Model review remains fallible."
  }
}
```

## q1: Which characteristic is expressly included alongside site, room count, finished area and style in Fannie Mae’s illustrative U.S. comparable-sales list?

- A. Construction age
- B. Solar orientation
- C. Condition
- D. Ceiling height

Correct: C

Condition is expressly included in the cited list. Fannie Mae says the characteristics include, but are not limited to, these examples. This Question identifies one named example; it does not claim the list is exhaustive or that other characteristics cannot matter.

Evidence: s-42029cacb75b4764 / p-363e5c20abb16014

> #### Selection of Comparable Sales
>
> The appraiser is responsible for determining which comparables are the best and most appropriate for the assignment. Fannie Mae expects the appraiser to account for all factors that affect value when completing the analysis. Comparable sales should have similar physical and legal characteristics when compared to the subject property. These characteristics include, but are not limited to, site, room count, finished area, style, and condition. External factors, including Federal Emergency Management Agency (FEMA) designated flood zone, should be given consideration when selecting comparables.
>
> When choosing comparable sales, the appraiser should examine the market area of the subject property, assess its characteristics, and identify similar comparable sales. Market area is defined as the geographic region, for a subject property, from which most demand comes and in which most of the competition is located. This does not mean comparable sales must be identical to the subject property, but instead should be competitive and appeal to the same market participants that would also consider purchasing the subject property. If the available comparable sales are not similar, the appraiser needs to decide whether an expansion of the market area search is appropriate. If this occurs, the appraiser must provide commentary to explain the rationale for selecting comparable sales outside the subject's market area and make location adjustments if warranted.
>
> Comparable sales from within the same market area (including subdivision or project) as the subjec

## q2: In Fannie Mae's Comparable Sales guide, what is a market area?

- A. The geographic region from which most demand comes and in which most competition is located
- B. The broader county where most listings are advertised and most sales occur
- C. The neighborhood boundary used by the local tax assessor for valuation
- D. The area where the subject property is physically located, regardless of demand

Correct: A

The guide defines market area as the geographic region from which most demand comes and in which most competition is located. That definition is stated directly, so A is correct.

Evidence: s-42029cacb75b4764 / p-363e5c20abb16014

> #### Selection of Comparable Sales
>
> The appraiser is responsible for determining which comparables are the best and most appropriate for the assignment. Fannie Mae expects the appraiser to account for all factors that affect value when completing the analysis. Comparable sales should have similar physical and legal characteristics when compared to the subject property. These characteristics include, but are not limited to, site, room count, finished area, style, and condition. External factors, including Federal Emergency Management Agency (FEMA) designated flood zone, should be given consideration when selecting comparables.
>
> When choosing comparable sales, the appraiser should examine the market area of the subject property, assess its characteristics, and identify similar comparable sales. Market area is defined as the geographic region, for a subject property, from which most demand comes and in which most of the competition is located. This does not mean comparable sales must be identical to the subject property, but instead should be competitive and appeal to the same market participants that would also consider purchasing the subject property. If the available comparable sales are not similar, the appraiser needs to decide whether an expansion of the market area search is appropriate. If this occurs, the appraiser must provide commentary to explain the rationale for selecting comparable sales outside the subject's market area and make location adjustments if warranted.
>
> Comparable sales from within the same market area (including subdivision or project) as the subjec

## q3: According to RICS' comparable evidence guidance, which principle says a buyer would not pay more for an item than the cost of acquiring a satisfactory substitute?

- A. Anticipation
- B. Contribution
- C. Highest and best use
- D. Substitution

Correct: D

RICS states that valuation relies on the principle of substitution, meaning a buyer will not pay more than the cost of a satisfactory substitute. Therefore D is the correct principle.

Evidence: s-fd03a55795d9c018 / p-38fc740a614851ea

> A comparable can be defined as an item of information used during the valuation process as
> evidence to support the valuation of another, similar item. Comparable evidence comprises a
> range of relevant data used by the valuer to support a valuation.
> Valuation of any asset relies on the well-established economic principle of substitution.
> This states that the buyer of an item would not pay more for it than the cost of acquiring a
> satisfactory substitute. Therefore, a person assessing the price to pay for a particular item
> will normally look to the price achieved for similar items in the market (the comparable
> evidence) and make a bid accordingly.
> Ideally, comparable evidence should be:
> • comprehensive – there should be several comparables rather than a single transaction or event
> • very similar or, if possible, identical to the item being valued
> • recent, i.e. representative of the market on the date of valuation
> • the result of an arm’s-length transaction in the market
> • verifiable
> • consistent with local market practice and
> • the result of underlying demand, i.e. comparable transactions have taken place with enough potential bidders to create an active market.
>
> Comparable evidence underpins the valuation of almost all traded assets. Provided the above criteria are met, it should provide an accurate indication of value. Challenges arise, however, when considering assets that trade in less active markets and/ or where there are significant differences between the assets providing the evidence and the asset being valued. In such circumstances the evidence avail

## q4: When two similar properties differ in state of repair, which possible basis for a condition adjustment does RICS give?

- A. The poorer property’s original construction cost as the renovation allowance.
- B. The cost of bringing the poorer property up to the better property’s standard.
- C. The better property’s recent maintenance bills as the renovation allowance.
- D. The difference between the properties’ insured replacement values as the allowance.

Correct: B

RICS gives the cost of renovating the poorer property to the better building’s standard as a possible adjustment basis. It also cautions that market reaction, uncertainty and renovation time may matter, so this is not an automatic or complete valuation formula.

Evidence: s-fd03a55795d9c018 / p-76ee7a45e0bdb601

> 6.2 Making adjustments
>
> It is relatively rare to find comparable evidence that exactly matches the property being valued, so adjustments will be required to allow for differences in the various factors that may affect value. These include location, building specification, condition and size, tenure and lease terms, timing of the transaction, letting or sale incentives, energy efficiency and adaptability. Some adjustments may be assessed quantitatively. For example, when assessing rental value, if the tenant is responsible for the costs of insurance under the terms of the lease while in a comparable property the landlord bears these costs, an adjustment should be incorporated into the analysis to take account of the cost difference.
>
> IP18
>
> Another frequently encountered situation is where two similar properties are in different
> states of repair. In this situation, an adjustment could be made to allow for the cost of
> renovating the property in the poorer condition up to the standard of the better building.
> However, care is needed in this approach because in practice, a purchaser might not just
> make an allowance for the estimated cost of works, but could, for example, make a further
> adjustment to reflect uncertainties over the costs and the time taken to renovate. The valuer
> should therefore consider how a purchaser in the market would respond to differences
> between the asset being valued and the comparable evidence – simple cost adjustment may
> not be sufficient.
> Other adjustments may require the valuer to make a qualitative judgement based on
> experience and knowledg

## q5: In Principles of Real Estate Practice, published by Performance Programs Company and hosted here by McKissock, which location factor is explicitly identified in the cited paragraph?

- A. Reported crime rates in neighboring blocks.
- B. School admission boundaries for nearby districts.
- C. Neighborhood desirability and appearance.
- D. Travel time to major employment centres.

Correct: C

The cited textbook paragraph names neighborhood desirability and appearance, zoning restrictions and general price levels. The Question asks which factor this paragraph explicitly identifies. McKissock hosts the chapter; the textbook publisher is Performance Programs Company. The other choices are plausible location considerations but are not named in this retained paragraph.

Evidence: s-f0203930fab04661 / p-7b6929a927c6bc08

> An adjustment may be made if there are differences between the comparable's location and the subject's, including neighborhood desirability and appearance, zoning restrictions, and general price levels.

## Retained Sources (excerpts, not full articles)

```json
[
  {
    "id": "s-42029cacb75b4764",
    "url": "https://guide-selling.fanniemae.com/sel/b4-1.3-08/comparable-sales",
    "title": "Comparable Sales | Fannie Mae",
    "retrieved_at": "2026-12-04T05:52:04.612569Z",
    "publication_date": null,
    "passages": [
      {
        "id": "p-363e5c20abb16014",
        "text": "#### Selection of Comparable Sales\n\nThe appraiser is responsible for determining which comparables are the best and most appropriate for the assignment. Fannie Mae expects the appraiser to account for all factors that affect value when completing the analysis. Comparable sales should have similar physical and legal characteristics when compared to the subject property. These characteristics include, but are not limited to, site, room count, finished area, style, and condition. External factors, including Federal Emergency Management Agency (FEMA) designated flood zone, should be given consideration when selecting comparables.\n\nWhen choosing comparable sales, the appraiser should examine the market area of the subject property, assess its characteristics, and identify similar comparable sales. Market area is defined as the geographic region, for a subject property, from which most demand comes and in which most of the competition is located. This does not mean comparable sales must be identical to the subject property, but instead should be competitive and appeal to the same market participants that would also consider purchasing the subject property. If the available comparable sales are not similar, the appraiser needs to decide whether an expansion of the market area search is appropriate. If this occurs, the appraiser must provide commentary to explain the rationale for selecting comparable sales outside the subject's market area and make location adjustments if warranted.\n\nComparable sales from within the same market area (including subdivision or project) as the subjec"
      },
      {
        "id": "p-08f7f2083af7638e",
        "text": "A minimum of three closed comparables must be reported in the sales comparison approach. Additional comparable sales may be"
      }
    ],
    "context": {
      "source_id": "s-42029cacb75b4764",
      "publisher": "Fannie Mae",
      "authority": "industry",
      "suitability_note": "Direct appraisal guidance with explicit comparable-sales characteristics and market-area definition; the stem names the guide.",
      "geography": null,
      "segment": "comparable sales",
      "metric": null,
      "reporting_period": null
    }
  },
  {
    "id": "s-fd03a55795d9c018",
    "url": "https://www.rics.org/content/dam/ricsglobal/documents/standards/Comparable%20evidence%20in%20real%20estate%20valuation.pdf",
    "title": "Comparable evidence in real estate valuation",
    "retrieved_at": "2026-12-04T05:52:04.612569Z",
    "publication_date": null,
    "passages": [
      {
        "id": "p-38fc740a614851ea",
        "text": "A comparable can be defined as an item of information used during the valuation process as \nevidence to support the valuation of another, similar item. Comparable evidence comprises a \nrange of relevant data used by the valuer to support a valuation. \nValuation of any asset relies on the well-established economic principle of substitution. \nThis states that the buyer of an item would not pay more for it than the cost of acquiring a \nsatisfactory substitute. Therefore, a person assessing the price to pay for a particular item \nwill normally look to the price achieved for similar items in the market (the comparable \nevidence) and make a bid accordingly. \nIdeally, comparable evidence should be: \n\u2022 comprehensive \u2013 there should be several comparables rather than a single transaction or event \n\u2022 very similar or, if possible, identical to the item being valued \n\u2022 recent, i.e. representative of the market on the date of valuation \n\u2022 the result of an arm\u2019s-length transaction in the market \n\u2022 verifiable \n\u2022 consistent with local market practice and \n\u2022 the result of underlying demand, i.e. comparable transactions have taken place with enough potential bidders to create an active market. \n\nComparable evidence underpins the valuation of almost all traded assets. Provided the above criteria are met, it should provide an accurate indication of value. Challenges arise, however, when considering assets that trade in less active markets and/ or where there are significant differences between the assets providing the evidence and the asset being valued. In such circumstances the evidence avail"
      },
      {
        "id": "p-73e8f1f4bad503e4",
        "text": "Comparable evidence is widely used in real estate valuation, even though comparables may not always meet the criteria set out in section 2. There are several reasons for this.\n\n\u2022 A limited number of available comparable transactions: real estate transactions are relatively infrequent compared with those for many other assets such as, for example, listed shares. \n\u2022 A lack of up-to-date evidence: relatively infrequent transactions may mean that evidence is sometimes out-of-date. \n\u2022 Special purchasers: some purchasers may be willing to pay more than the market value for a real estate asset because they have an over-riding motivation, for example ownership of an adjoining plot of land. In these circumstances the price achieved may not provide evidence of the asset\u2019s current market value. \n\u2022 A lack of similar or identical evidence: the complex nature of real estate means that its value is derived from numerous factors, ranging from location to use, size, construction and efficiency of buildings, tenure and tenancy. It is therefore very unlikely that a comparable will be identical to the real estate being valued. \n\u2022 Real estate markets are not fully transparent: information on transactions is often not publicly available, and even when it is available it may be out-of-date, lacking in detail or inaccurate. This situation is encountered worldwide, but transactional evidence is particularly difficult to obtain in developing markets. \n\nFor all these reasons, comparable evidence will probably never perfectly match the real estate asset subject to valuation. The valuer will, therefore"
      },
      {
        "id": "p-76ee7a45e0bdb601",
        "text": "6.2 Making adjustments\n\nIt is relatively rare to find comparable evidence that exactly matches the property being valued, so adjustments will be required to allow for differences in the various factors that may affect value. These include location, building specification, condition and size, tenure and lease terms, timing of the transaction, letting or sale incentives, energy efficiency and adaptability. Some adjustments may be assessed quantitatively. For example, when assessing rental value, if the tenant is responsible for the costs of insurance under the terms of the lease while in a comparable property the landlord bears these costs, an adjustment should be incorporated into the analysis to take account of the cost difference.\n\nIP18\n\nAnother frequently encountered situation is where two similar properties are in different \nstates of repair. In this situation, an adjustment could be made to allow for the cost of \nrenovating the property in the poorer condition up to the standard of the better building. \nHowever, care is needed in this approach because in practice, a purchaser might not just \nmake an allowance for the estimated cost of works, but could, for example, make a further \nadjustment to reflect uncertainties over the costs and the time taken to renovate. The valuer \nshould therefore consider how a purchaser in the market would respond to differences \nbetween the asset being valued and the comparable evidence \u2013 simple cost adjustment may \nnot be sufficient. \nOther adjustments may require the valuer to make a qualitative judgement based on \nexperience and knowledg"
      }
    ],
    "context": {
      "source_id": "s-fd03a55795d9c018",
      "publisher": "RICS",
      "authority": "industry",
      "suitability_note": "Professional valuation guidance directly states the substitution principle and the condition-adjustment example used in the questions.",
      "geography": null,
      "segment": "comparable evidence / adjustments",
      "metric": null,
      "reporting_period": null
    }
  },
  {
    "id": "s-e26a5fe293e05c5d",
    "url": "https://selling-guide.fanniemae.com/sel/b4-1.3-07/sales-comparison-approach-section-appraisal-report",
    "title": "Sales Comparison Approach Section of the Appraisal Report | Fannie Mae",
    "retrieved_at": "2026-12-04T05:52:04.612569Z",
    "publication_date": null,
    "passages": [
      {
        "id": "p-2c4d1ecd92f5481f",
        "text": "The appraiser\u2019s analysis of a property must take into consideration all factors that have an effect on value. ... This is particularly important in changing (increasing or declining values) markets."
      },
      {
        "id": "p-4be1f15d7c75b9a1",
        "text": "The appraiser must state the specific data source"
      }
    ],
    "context": null
  },
  {
    "id": "s-132846a37c10d772",
    "url": "https://parea.appraisalinstitute.org/web_objects/CR/CN10/resources/new/CN10_Resource18_Sales_Comparison_Approach_Adjustments_Guidance.pdf",
    "title": "Market Conditions: GLA: Garage/Carport: Amenities:",
    "retrieved_at": "2026-12-04T05:52:04.612569Z",
    "publication_date": null,
    "passages": [
      {
        "id": "p-c9a81751d3c0cb91",
        "text": "Condition: 15252 N 100th Street, Unit 1156 has not been updated since initially constructed based on \nthe interior photographs from the MLS resource."
      },
      {
        "id": "p-24bda458e2d17b33",
        "text": "Unit 1258, which has been updated similar to the subject, you could support a condition adjustment."
      }
    ],
    "context": null
  },
  {
    "id": "s-f0203930fab04661",
    "url": "https://vc5.mckissock.com/vc5/vc/courses/rex/prep_book/chapter_16.pdf",
    "title": "Appraising and Estimating",
    "retrieved_at": "2026-12-04T05:52:04.612569Z",
    "publication_date": null,
    "passages": [
      {
        "id": "p-7b6929a927c6bc08",
        "text": "An adjustment may be made if there are differences between the comparable's location and the subject's, including neighborhood desirability and appearance, zoning restrictions, and general price levels."
      },
      {
        "id": "p-47d8c80c481b4c2c",
        "text": "Adjustments may be made for marketable"
      }
    ],
    "context": {
      "source_id": "s-f0203930fab04661",
      "publisher": "Performance Programs Company",
      "authority": "industry",
      "suitability_note": "Principles of Real Estate Practice, chapter 16. Performance Programs Company is the publisher; McKissock hosts this chapter. Publisher attribution corrected after Vincent\u2019s review and checked against the publisher\u2019s official title page. The original retrieved URL/title/passage are retained.",
      "geography": null,
      "segment": "location adjustments",
      "metric": null,
      "reporting_period": null
    }
  }
]
```
