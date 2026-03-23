-- =============================================================================
-- Table: rossmann_train
-- Source file: train.csv
-- Description: Historical daily sales data for Rossmann stores
-- =============================================================================
CREATE OR REPLACE EXTERNAL TABLE `rossmann_kaggle.rossmann_train`
(
  -- Unique store identifier
  Store           INT64
    OPTIONS (description = 'Unique store identifier'),

  -- Day of the week (1 = Monday, 7 = Sunday)
  DayOfWeek       INT64
    OPTIONS (description = 'Day of the week: 1 = Monday, 7 = Sunday'),

  -- Sales date
  Date            DATE
    OPTIONS (description = 'Sales date'),

  -- Turnover on a given day (target variable)
  Sales           INT64
    OPTIONS (description = 'Store turnover on a given day (value to predict). 0 when the store is closed'),

  -- Number of customers on a given day
  Customers       INT64
    OPTIONS (description = 'Number of customers on a given day'),

  -- Whether the store was open
  Open            INT64
    OPTIONS (description = 'Whether the store was open: 0 = closed, 1 = open'),

  -- Whether the store was running a promotion on that day
  Promo           INT64
    OPTIONS (description = 'Whether the store was running a promotion on that day: 0 = no, 1 = yes'),

  -- Type of public holiday
  StateHoliday    STRING
    OPTIONS (description = 'Type of public holiday: a = public holiday, b = Easter, c = Christmas, 0 = none. Most stores are closed on public holidays'),

  -- Whether schools were closed on that day
  SchoolHoliday   STRING
    OPTIONS (description = 'Whether the store was affected by the closure of public schools on that day: 0 = no, 1 = yes')
)
OPTIONS (
  description         = 'Historical daily sales data for Rossmann stores. Source: Kaggle Rossmann Store Sales competition (train.csv).',
  format              = 'CSV',
  uris                = ['gs://adk-data001/rossmann-kaggle/train.csv'],
  skip_leading_rows   = 1,
  null_marker         = '',
  field_delimiter     = ',',
  quote               = '"',
  allow_quoted_newlines = FALSE,
  allow_jagged_rows   = FALSE
);


-- =============================================================================
-- Table: rossmann_stores
-- Source file: store.csv
-- Description: Rossmann store metadata (types, promotions, competition)
-- =============================================================================
CREATE OR REPLACE EXTERNAL TABLE `rossmann_kaggle.rossmann_stores`
(
  -- Unique store identifier (join key with the train table)
  Store                       INT64
    OPTIONS (description = 'Unique store identifier. Join key linking to the rossmann_train table'),

  -- Store model / type
  StoreType                   STRING
    OPTIONS (description = 'Store model: a, b, c, or d — four different store types'),

  -- Assortment level
  Assortment                  STRING
    OPTIONS (description = 'Assortment level: a = basic, b = extra, c = extended'),

  -- Distance to the nearest competitor
  CompetitionDistance         FLOAT64
    OPTIONS (description = 'Distance in metres to the nearest competitor store'),

  -- Month in which the nearest competitor opened
  CompetitionOpenSinceMonth   INT64
    OPTIONS (description = 'Approximate month (1–12) when the nearest competitor store opened. NULL if unknown'),

  -- Year in which the nearest competitor opened
  CompetitionOpenSinceYear    INT64
    OPTIONS (description = 'Approximate year when the nearest competitor store opened. NULL if unknown'),

  -- Whether the store participates in Promo2
  Promo2                      INT64
    OPTIONS (description = 'Consecutive and recurring promotion: 0 = store does not participate, 1 = store participates'),

  -- Calendar week from which the store participates in Promo2
  Promo2SinceWeek             INT64
    OPTIONS (description = 'Calendar week of the year from which the store started participating in Promo2. NULL if Promo2 = 0'),

  -- Year in which the store started participating in Promo2
  Promo2SinceYear             INT64
    OPTIONS (description = 'Year from which the store started participating in Promo2. NULL if Promo2 = 0'),

  -- Months in which successive Promo2 rounds start
  PromoInterval               STRING
    OPTIONS (description = 'Months in which new Promo2 intervals start, e.g. "Jan,Apr,Jul,Oct". NULL or empty if Promo2 = 0')
)
OPTIONS (
  description         = 'Rossmann store metadata: store types, assortment levels, competition data, and recurring promotion details. Source: Kaggle Rossmann Store Sales competition (store.csv).',
  format              = 'CSV',
  uris                = ['gs://adk-data001/rossmann-kaggle/store.csv'],
  skip_leading_rows   = 1,
  null_marker         = '',
  field_delimiter     = ',',
  quote               = '"',
  allow_quoted_newlines = FALSE,
  allow_jagged_rows   = TRUE  -- some records have empty trailing columns (Promo2SinceWeek/Year/PromoInterval)
);


-- =============================================================================
-- Sample query joining both tables
-- =============================================================================
/*
SELECT
  t.Date,
  t.Store,
  s.StoreType,
  s.Assortment,
  t.Sales,
  t.Customers,
  t.Promo,
  s.Promo2,
  t.StateHoliday,
  t.SchoolHoliday
FROM
  `rossmann_kaggle.rossmann_train`  AS t
JOIN
  `rossmann_kaggle.rossmann_stores` AS s USING (Store)
WHERE
  t.Open = 1
ORDER BY
  t.Date DESC,
  t.Store
LIMIT 100;
*/
