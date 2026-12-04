# Saved real Quiz: valuation-fundamentals

Original generation record: https://github.com/vincentoei/99Learn/blob/feat/issue-7-evaluation-evidence/docs/evaluation/remediation/valuation-fundamentals-release.json

Retained unchanged. Playback makes no paid call. Model review is fallible. See [personal owner review and findings](../owner-review.md). These are evaluation samples, not a guarantee of content quality.

Topic: Property valuation fundamentals: comparable sales, location and condition
Difficulty: easy; count: 5
Generated: 2026-12-04T05:56:13.482614Z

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
    "generated_at": "2026-12-04T05:56:13.482614Z",
    "elapsed_ms": 31749,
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
        "elapsed_ms": 5328,
        "status": "complete",
        "usage": {
          "prompt_tokens": 2360,
          "completion_tokens": 722,
          "total_tokens": 3082,
          "cost": 0.012019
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
        "elapsed_ms": 10472,
        "status": "complete",
        "usage": {
          "prompt_tokens": 3184,
          "completion_tokens": 1883,
          "total_tokens": 5067,
          "cost": 0.0108615
        }
      },
      {
        "stage": "review",
        "requested_model": "openai/gpt-5.4-mini",
        "actual_model": "openai/gpt-5.4-mini",
        "provider": "OpenAI",
        "max_tokens": 6000,
        "temperature": null,
        "reasoning_effort": "medium",
        "elapsed_ms": 15946,
        "status": "complete",
        "usage": {
          "prompt_tokens": 5753,
          "completion_tokens": 2631,
          "total_tokens": 8384,
          "cost": 0.01615425
        }
      }
    ],
    "review_notice": "Model review is fallible and does not guarantee correctness."
  }
}
```

## q1: According to Fannie Mae’s guidance on comparable sales, which external factor is explicitly named as something the appraiser should consider when selecting comparables?

- A. Room count
- B. Style
- C. FEMA-designated flood zone
- D. Finished area

Correct: C

The passage says external factors, including FEMA-designated flood zone, should be given consideration when selecting comparables. The correct choice is the explicitly named external factor.

Evidence: s-42029cacb75b4764 / p-363e5c20abb16014

> #### Selection of Comparable Sales
>
> The appraiser is responsible for determining which comparables are the best and most appropriate for the assignment. Fannie Mae expects the appraiser to account for all factors that affect value when completing the analysis. Comparable sales should have similar physical and legal characteristics when compared to the subject property. These characteristics include, but are not limited to, site, room count, finished area, style, and condition. External factors, including Federal Emergency Management Agency (FEMA) designated flood zone, should be given consideration when selecting comparables.
>
> When choosing comparable sales, the appraiser should examine the market area of the subject property, assess its characteristics, and identify similar comparable sales. Market area is defined as the geographic region, for a subject property, from which most demand comes and in which most of the competition is located. This does not mean comparable sales must be identical to the subject property, but instead should be competitive and appeal to the same market participants that would also consider purchasing the subject property. If the available comparable sales are not similar, the appraiser needs to decide whether an expansion of the market area search is appropriate. If this occurs, the appraiser must provide commentary to explain the rationale for selecting comparable sales outside the subject's market area and make location adjustments if warranted.
>
> Comparable sales from within the same market area (including subdivision or project) as the subjec

## q2: In Fannie Mae’s comparable-sales guidance, how is the subject property’s market area defined?

- A. The county where the property is physically located
- B. The citywide area used for all appraisals in the region
- C. The area where the subject property has the highest assessed tax rate
- D. The geographic region from which most demand comes and in which most of the competition is located

Correct: D

The passage defines market area as the geographic region for a subject property from which most demand comes and in which most of the competition is located. The reasoning is simple recall of the definition stated in the source.

Evidence: s-42029cacb75b4764 / p-363e5c20abb16014

> #### Selection of Comparable Sales
>
> The appraiser is responsible for determining which comparables are the best and most appropriate for the assignment. Fannie Mae expects the appraiser to account for all factors that affect value when completing the analysis. Comparable sales should have similar physical and legal characteristics when compared to the subject property. These characteristics include, but are not limited to, site, room count, finished area, style, and condition. External factors, including Federal Emergency Management Agency (FEMA) designated flood zone, should be given consideration when selecting comparables.
>
> When choosing comparable sales, the appraiser should examine the market area of the subject property, assess its characteristics, and identify similar comparable sales. Market area is defined as the geographic region, for a subject property, from which most demand comes and in which most of the competition is located. This does not mean comparable sales must be identical to the subject property, but instead should be competitive and appeal to the same market participants that would also consider purchasing the subject property. If the available comparable sales are not similar, the appraiser needs to decide whether an expansion of the market area search is appropriate. If this occurs, the appraiser must provide commentary to explain the rationale for selecting comparable sales outside the subject's market area and make location adjustments if warranted.
>
> Comparable sales from within the same market area (including subdivision or project) as the subjec

## q3: Under RICS guidance on comparable evidence, what economic principle underpins valuation?

- A. Substitution, meaning a buyer would not pay more than the cost of a satisfactory substitute
- B. Contribution, meaning each feature is valued only by its replacement cost
- C. Anticipation, meaning prices are set by future tax savings
- D. Supply and demand, meaning the highest listed price sets value

Correct: A

RICS states that valuation relies on the well-established economic principle of substitution: a buyer would not pay more than the cost of acquiring a satisfactory substitute. The correct answer matches that stated principle.

Evidence: s-fd03a55795d9c018 / p-ad0775e7a9ef5752

> ### 2 General principles of comparable evidence
>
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
> Comparable evidence underpins the valuation of almost all traded assets. Provided the above criteria are met, it should provide an accurate indication of value. Challenges arise, however, when considering assets that trade in less active markets and/ or where there are significant differences between the assets providing the evidence and the asset being

## q4: According to RICS guidance, when two similar properties are in different states of repair, what adjustment may be made?

- A. An adjustment for the difference in land tenure
- B. An adjustment for the cost of renovating the poorer property up to the better standard
- C. An adjustment based only on the sale date of each property
- D. An adjustment to match the number of rooms in the better property

Correct: B

The passage says that when two similar properties are in different states of repair, an adjustment could be made to allow for the cost of renovating the poorer condition property up to the standard of the better building. The answer uses that exact reasoning.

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

## q5: In the McKissock appraisal adjustment guidance, which factor is listed as a reason two properties in different neighborhoods or blocks may vary in value?

- A. Room count
- B. Finished area
- C. School quality
- D. Construction style

Correct: C

The passage says locational adjustments may be needed because value can vary due to factors like school quality, proximity to amenities or nuisances, or neighborhood appeal. The correct choice is one of the explicitly listed factors.

Evidence: s-5af2675dde4cb6f7 / p-a1cbbeebc3db530f

> Locational adjustments account for ... Even within the same market area, properties in different neighborhoods—or even different blocks—may vary in value due to factors like school quality, proximity to amenities or nuisances, or neighborhood appeal.

## Retained Sources (excerpts, not full articles)

```json
[
  {
    "id": "s-42029cacb75b4764",
    "url": "https://guide-selling.fanniemae.com/sel/b4-1.3-08/comparable-sales",
    "title": "Comparable Sales | Fannie Mae",
    "retrieved_at": "2026-12-04T05:55:47.061887Z",
    "publication_date": null,
    "passages": [
      {
        "id": "p-363e5c20abb16014",
        "text": "#### Selection of Comparable Sales\n\nThe appraiser is responsible for determining which comparables are the best and most appropriate for the assignment. Fannie Mae expects the appraiser to account for all factors that affect value when completing the analysis. Comparable sales should have similar physical and legal characteristics when compared to the subject property. These characteristics include, but are not limited to, site, room count, finished area, style, and condition. External factors, including Federal Emergency Management Agency (FEMA) designated flood zone, should be given consideration when selecting comparables.\n\nWhen choosing comparable sales, the appraiser should examine the market area of the subject property, assess its characteristics, and identify similar comparable sales. Market area is defined as the geographic region, for a subject property, from which most demand comes and in which most of the competition is located. This does not mean comparable sales must be identical to the subject property, but instead should be competitive and appeal to the same market participants that would also consider purchasing the subject property. If the available comparable sales are not similar, the appraiser needs to decide whether an expansion of the market area search is appropriate. If this occurs, the appraiser must provide commentary to explain the rationale for selecting comparable sales outside the subject's market area and make location adjustments if warranted.\n\nComparable sales from within the same market area (including subdivision or project) as the subjec"
      }
    ],
    "context": {
      "source_id": "s-42029cacb75b4764",
      "publisher": "Fannie Mae",
      "authority": "industry",
      "suitability_note": "Authoritative industry guidance on comparable sales; the stem correctly names Fannie Mae and the passage explicitly states the relevant factors.",
      "geography": null,
      "segment": null,
      "metric": null,
      "reporting_period": null
    }
  },
  {
    "id": "s-e26a5fe293e05c5d",
    "url": "https://selling-guide.fanniemae.com/sel/b4-1.3-07/sales-comparison-approach-section-appraisal-report",
    "title": "Sales Comparison Approach Section of the Appraisal Report | Fannie Mae",
    "retrieved_at": "2026-12-04T05:55:47.061887Z",
    "publication_date": null,
    "passages": [
      {
        "id": "p-6bbd2bca44640ca4",
        "text": "The appraiser\u2019s analysis of a property must take into consideration all factors that have an effect on value. The appraiser must analyze all closed sales, contract ... This is particularly important in changing (increasing or declining values) markets."
      }
    ],
    "context": null
  },
  {
    "id": "s-5af2675dde4cb6f7",
    "url": "https://www.mckissock.com/blog/appraisal/appraisal-adjustments-types-methods-and-cheat-sheet/",
    "title": "Appraisal Adjustments Guide | McKissock Learning",
    "retrieved_at": "2026-12-04T05:55:47.061887Z",
    "publication_date": null,
    "passages": [
      {
        "id": "p-a1cbbeebc3db530f",
        "text": "Locational adjustments account for ... Even within the same market area, properties in different neighborhoods\u2014or even different blocks\u2014may vary in value due to factors like school quality, proximity to amenities or nuisances, or neighborhood appeal."
      }
    ],
    "context": {
      "source_id": "s-5af2675dde4cb6f7",
      "publisher": "McKissock Learning",
      "authority": "industry",
      "suitability_note": "Industry training material that gives a direct example of locational adjustment; acceptable for the example-based question.",
      "geography": null,
      "segment": null,
      "metric": null,
      "reporting_period": null
    }
  },
  {
    "id": "s-fd03a55795d9c018",
    "url": "https://www.rics.org/content/dam/ricsglobal/documents/standards/Comparable%20evidence%20in%20real%20estate%20valuation.pdf",
    "title": "Comparable evidence in real estate valuation",
    "retrieved_at": "2026-12-04T05:55:47.061887Z",
    "publication_date": null,
    "passages": [
      {
        "id": "p-ad0775e7a9ef5752",
        "text": "### 2 General principles of comparable evidence\n\nA comparable can be defined as an item of information used during the valuation process as \nevidence to support the valuation of another, similar item. Comparable evidence comprises a \nrange of relevant data used by the valuer to support a valuation. \nValuation of any asset relies on the well-established economic principle of substitution. \nThis states that the buyer of an item would not pay more for it than the cost of acquiring a \nsatisfactory substitute. Therefore, a person assessing the price to pay for a particular item \nwill normally look to the price achieved for similar items in the market (the comparable \nevidence) and make a bid accordingly. \nIdeally, comparable evidence should be: \n\u2022 comprehensive \u2013 there should be several comparables rather than a single transaction or event \n\u2022 very similar or, if possible, identical to the item being valued \n\u2022 recent, i.e. representative of the market on the date of valuation \n\u2022 the result of an arm\u2019s-length transaction in the market \n\u2022 verifiable \n\u2022 consistent with local market practice and \n\u2022 the result of underlying demand, i.e. comparable transactions have taken place with enough potential bidders to create an active market. \n\nComparable evidence underpins the valuation of almost all traded assets. Provided the above criteria are met, it should provide an accurate indication of value. Challenges arise, however, when considering assets that trade in less active markets and/ or where there are significant differences between the assets providing the evidence and the asset being"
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
      "suitability_note": "Professional standards guidance on comparable evidence and valuation adjustments; suitable for the principle and condition-adjustment questions.",
      "geography": null,
      "segment": null,
      "metric": null,
      "reporting_period": null
    }
  },
  {
    "id": "s-960ab83203d2aec9",
    "url": "https://professional.sauder.ubc.ca/re_creditprogram/course_resources/courses/content/330/330_wkbk_lesson_08.pdf",
    "title": "The Direct Comparison Approach \u2014 Part I",
    "retrieved_at": "2026-12-04T05:55:47.061887Z",
    "publication_date": null,
    "passages": [
      {
        "id": "p-89ded34ab56b953c",
        "text": "A location adjustment is made to adjust for comparables which are similar to the subject, except for the fact that they are in a different location which has some impact on value. An adjustment must be made to reflect how the value of a better or poorer"
      }
    ],
    "context": null
  }
]
```
