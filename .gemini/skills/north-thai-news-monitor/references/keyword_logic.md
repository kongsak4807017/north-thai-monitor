# Keyword and Categorization Logic

This guide explains how news items are categorized and prioritized in the North Thai Monitor project.

## Categorization Rules

Categorization is performed by matching keywords in the title and content of news items.

### 1. Categories

Current categories defined in `backend/app/services/rss_crawler.py`:

-   **Disaster** (`disaster`): Natural disasters, fires, floods, earthquakes.
    -   *Keywords:* น้ำท่วม, ดินถล่ม, ไฟป่า, แผ่นดินไหว, ภัยแล้ง, flood, landslide, wildfire.
-   **Health** (`health`): Diseases, epidemics, air pollution.
    -   *Keywords:* ไข้เลือดออก, โรคระบาด, PM2.5, หมอกควัน, โควิด, dengue, epidemic.
-   **Security** (`security`): Accidents, crime, drugs.
    -   *Keywords:* อุบัติเหตุ, ยาเสพติด, accident, drug.
-   **Economy** (`economy`): Prices, agriculture, tourism.
    -   *Keywords:* ราคา, การเกษตร, ท่องเที่ยว, price, agriculture, tourism.
-   **Social** (`social`): Education, quality of life, poverty.
    -   *Keywords:* การศึกษา, คุณภาพชีวิต, education, poverty.
-   **General** (`general`): All other news.

### 2. Severity Levels

Severity is determined based on the category and additional "critical" keywords.

-   **Critical**: High-impact disaster or health events involving loss of life or severe injury.
    -   *Keywords:* ดับ, ตาย, บาดเจ็บสาหัส, evacuate, เสียชีวิต.
-   **High**: Severe disasters or outbreaks.
    -   *Keywords:* ระบาด, epidemic.
-   **Medium**: Standard category matches.
-   **Low**: General news or minor issues.

## Location Extraction

The crawler uses regex to extract specific locations:

-   **Amphoe (District)**: `อ.`, `อำเภอ`
-   **Tambon (Sub-district)**: `ต.`, `ตำบล`

## Province Matching

Provinces are matched using the `provinces` keywords in `sources.json`. A news item can be associated with multiple provinces if several are mentioned.

## Customizing Keywords

To update the keywords:
1.  Open `data/sources.json`.
2.  Modify the `keywords` object.
3.  Restart the crawler to apply changes.

> **Note:** Keywords are case-insensitive and match against the combined title and description of the news item.
