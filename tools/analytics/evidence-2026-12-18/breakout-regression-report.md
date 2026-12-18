# Breakout Predictor Regression Report (`tools/analytics/breakout_regression.py`)

- **Owner-insights snapshots scanned:** `46`
- **Maturity filter:** `views >= 50` (excludes newborn `<50`-view artifacts with `100%` single-viewer retention)
- **YouTube insights directory present:** `False`

## Cross-Surface Predictor Summary

| Surface | Mature `n` | Excluded (`<50`) | Median Views | `>=5x` Breakouts | Strongest Predictor (ROC-AUC / Spearman `rho`) |
|---|---:|---:|---:|---:|---|
| Facebook | 22 | 1 | 300 | 3 (13.6%) | `comment_rate` (`AUC=0.6491`, `rho=0.4041`) |
| Facebook AiDiariesDaily | 39 | 13 | 307 | 7 (17.9%) | `avg_watch_s` (`AUC=0.9857`, `rho=0.679`) |
| Facebook Golden Hour Rewind | 13 | 5 | 284 | 0 (0.0%) | `comment_rate` (`AUC=None`, `rho=-0.5685`) |
| Facebook The Group Chat Replay | 14 | 2 | 508 | 4 (28.6%) | `retention_7s` (`AUC=1.0`, `rho=0.7319`) |
| Instagram | 10 | 7 | 142 | 0 (0.0%) | *Retention/engagement telemetry unavailable on this surface* |
| Instagram @ai.diaries.daily | 29 | 11 | 139 | 1 (3.4%) | `avg_watch_s` (`AUC=1.0`, `rho=0.7182`) |
| Threads | 1 | 12 | 75 | 0 (0.0%) | *Retention/engagement telemetry unavailable on this surface* |
| Threads @ai.diaries.daily | 1 | 48 | 76 | 0 (0.0%) | *Retention/engagement telemetry unavailable on this surface* |
| TikTok @aidiariesdaily | 68 | 18 | 410 | 13 (19.1%) | *Retention/engagement telemetry unavailable on this surface* |
| YouTube @AiDiariesDaily (stats.json) | 62 | 21 | 1887 | 9 (14.5%) | *Retention/engagement telemetry unavailable on this surface* |

## Facebook (`n=22`, median=`300`, `>=5x` threshold=`1500`)

| Metric | `n` | Spearman `rho` (`log10` views) | Pearson `r` | `>=5x` Breakout ROC-AUC | Median Non-Breakout | Median Breakout |
|---|---:|---:|---:|---:|---:|---:|
| `comment_rate` | 22 | 0.4041 | 0.724 | **0.6491** | 0.0 | 0.0 |

## Facebook AiDiariesDaily (`n=39`, median=`307`, `>=5x` threshold=`1535`)

| Metric | `n` | Spearman `rho` (`log10` views) | Pearson `r` | `>=5x` Breakout ROC-AUC | Median Non-Breakout | Median Breakout |
|---|---:|---:|---:|---:|---:|---:|
| `avg_watch_s` | 37 | 0.679 | 0.8397 | **0.9857** | 7.0 | 16.0 |
| `retention_7s` | 30 | 0.6948 | 0.7852 | **0.9653** | 22.41 | 49.23 |
| `completion_rate` | 34 | 0.5375 | 0.7377 | **0.963** | 3.42 | 11.86 |
| `retention_15s` | 33 | 0.6611 | 0.7769 | **0.9383** | 14.58 | 33.61 |
| `avg_pct_viewed` | 37 | 0.5363 | 0.6658 | **0.8857** | 18.82 | 38.97 |
| `net_follows_per_1k_views` | 37 | 0.7001 | 0.3032 | **0.8762** | 0.0 | 0.81 |
| `retention_3s` | 31 | 0.6403 | 0.5367 | **0.8462** | 45.91 | 62.73 |
| `engagement_rate` | 37 | -0.0075 | 0.3454 | **0.6286** | 1.11 | 0.98 |
| `comment_rate` | 39 | -0.491 | -0.3307 | **0.2277** | 0.35 | 0.05 |

### `Facebook AiDiariesDaily` — `retention_15s` Bucket Lift

| `retention_15s` Bucket | `n` | Median Views | Max Views | `>=5x` Breakout Rate | Median Follows / 1K |
|---|---:|---:|---:|---:|---:|
| `<15%` | 16 | 260.0 | 873 | 0.0% | 0.0 |
| `15-25%` | 11 | 425.0 | 3693 | 18.2% | 0.0 |
| `25-35%` | 4 | 1970.5 | 9881 | 50.0% | 0.65 |
| `>=35%` | 2 | 24357.5 | 41789 | 100.0% | 0.34 |

### `Facebook AiDiariesDaily` — `retention_7s` Hook-Cliff Lift

| `retention_7s` Bucket | `n` | Median Views | Max Views | `>=5x` Breakout Rate | Median Follows / 1K |
|---|---:|---:|---:|---:|---:|
| `<20%` | 7 | 232.0 | 669 | 0.0% | 0.0 |
| `20-35%` | 16 | 311.5 | 3693 | 6.2% | 0.0 |
| `35-50%` | 4 | 1951.5 | 9881 | 50.0% | 0.14 |
| `>=50%` | 3 | 41789.0 | 97772 | 100.0% | 0.38 |

## Facebook Golden Hour Rewind (`n=13`, median=`284`, `>=5x` threshold=`1420`)

| Metric | `n` | Spearman `rho` (`log10` views) | Pearson `r` | `>=5x` Breakout ROC-AUC | Median Non-Breakout | Median Breakout |
|---|---:|---:|---:|---:|---:|---:|
| `retention_3s` | 11 | -0.0347 | 0.1093 | **None** | 100.0 | None |
| `retention_7s` | 12 | -0.007 | -0.1849 | **None** | 50.24 | None |
| `retention_15s` | 13 | 0.1868 | -0.106 | **None** | 27.37 | None |
| `avg_watch_s` | 13 | 0.1276 | 0.0571 | **None** | 7.0 | None |
| `avg_pct_viewed` | 13 | -0.2473 | -0.3912 | **None** | 14.3 | None |
| `completion_rate` | 13 | 0.1484 | -0.0768 | **None** | 2.97 | None |
| `net_follows_per_1k_views` | 13 | 0.0376 | -0.0012 | **None** | 0.0 | None |
| `engagement_rate` | 13 | 0.044 | 0.2031 | **None** | 1.17 | None |
| `comment_rate` | 13 | -0.5685 | -0.6945 | **None** | 0.0 | None |

### `Facebook Golden Hour Rewind` — `retention_15s` Bucket Lift

| `retention_15s` Bucket | `n` | Median Views | Max Views | `>=5x` Breakout Rate | Median Follows / 1K |
|---|---:|---:|---:|---:|---:|
| `<15%` | 0 | None | None | None% | None |
| `15-25%` | 3 | 284.0 | 298 | 0.0% | 0.0 |
| `25-35%` | 6 | 287.5 | 558 | 0.0% | 0.9 |
| `>=35%` | 4 | 355.5 | 952 | 0.0% | 0.0 |

### `Facebook Golden Hour Rewind` — `retention_7s` Hook-Cliff Lift

| `retention_7s` Bucket | `n` | Median Views | Max Views | `>=5x` Breakout Rate | Median Follows / 1K |
|---|---:|---:|---:|---:|---:|
| `<20%` | 0 | None | None | None% | None |
| `20-35%` | 0 | None | None | None% | None |
| `35-50%` | 6 | 276.5 | 498 | 0.0% | 0.0 |
| `>=50%` | 6 | 285.5 | 952 | 0.0% | 0.0 |

## Facebook The Group Chat Replay (`n=14`, median=`508`, `>=5x` threshold=`2540`)

| Metric | `n` | Spearman `rho` (`log10` views) | Pearson `r` | `>=5x` Breakout ROC-AUC | Median Non-Breakout | Median Breakout |
|---|---:|---:|---:|---:|---:|---:|
| `retention_7s` | 14 | 0.7319 | 0.7542 | **1.0** | 54.46 | 76.16 |
| `avg_pct_viewed` | 14 | 0.6659 | 0.7282 | **1.0** | 19.66 | 31.44 |
| `avg_watch_s` | 14 | 0.777 | 0.8843 | **0.9875** | 7.5 | 15.0 |
| `completion_rate` | 11 | 0.8364 | 0.52 | **0.9167** | 4.2 | 7.34 |
| `retention_15s` | 12 | 0.6573 | 0.6768 | **0.9062** | 32.76 | 51.7 |
| `engagement_rate` | 14 | 0.1912 | 0.2878 | **0.725** | 1.29 | 2.52 |
| `net_follows_per_1k_views` | 14 | 0.4995 | 0.0017 | **0.7** | 0.0 | 0.76 |
| `retention_3s` | 12 | -0.4255 | 0.1748 | **0.537** | 100.0 | 99.8 |
| `comment_rate` | 14 | -0.9648 | -0.7188 | **0.0** | 0.66 | 0.12 |

### `Facebook The Group Chat Replay` — `retention_15s` Bucket Lift

| `retention_15s` Bucket | `n` | Median Views | Max Views | `>=5x` Breakout Rate | Median Follows / 1K |
|---|---:|---:|---:|---:|---:|
| `<15%` | 0 | None | None | None% | None |
| `15-25%` | 2 | 240.5 | 250 | 0.0% | 0.0 |
| `25-35%` | 2 | 228.5 | 268 | 0.0% | 0.0 |
| `>=35%` | 8 | 2036.0 | 95158 | 50.0% | 0.3 |

### `Facebook The Group Chat Replay` — `retention_7s` Hook-Cliff Lift

| `retention_7s` Bucket | `n` | Median Views | Max Views | `>=5x` Breakout Rate | Median Follows / 1K |
|---|---:|---:|---:|---:|---:|
| `<20%` | 0 | None | None | None% | None |
| `20-35%` | 1 | 250.0 | 250 | 0.0% | 0.0 |
| `35-50%` | 1 | 268.0 | 268 | 0.0% | 0.0 |
| `>=50%` | 12 | 583.0 | 95158 | 33.3% | 0.0 |

## Instagram @ai.diaries.daily (`n=29`, median=`139`, `>=5x` threshold=`695`)

| Metric | `n` | Spearman `rho` (`log10` views) | Pearson `r` | `>=5x` Breakout ROC-AUC | Median Non-Breakout | Median Breakout |
|---|---:|---:|---:|---:|---:|---:|
| `avg_watch_s` | 28 | 0.7182 | 0.6968 | **1.0** | 10.0 | 25.0 |
| `net_follows_per_1k_views` | 28 | 0.448 | 0.8189 | **1.0** | 0.0 | 5.67 |
| `engagement_rate` | 28 | 0.4213 | 0.7029 | **1.0** | 0.8 | 6.24 |
| `comment_rate` | 29 | 0.317 | 0.7676 | **1.0** | 0.0 | 0.23 |

## YouTube Telemetry Gap Audit

- **Missing fields preventing YT regression:** `engaged_views, engaged_to_public_ratio, viewed_vs_swiped_away_pct, yt_avg_pct_viewed, long_impressions_ctr, long_avd_s`
- **Action:** Export YouTube Studio Shorts & Longs CSV/JSON into aidiaries-stats/youtube-insights/ using youtube_insights_template.json so Engaged Views + VvS feed this regression directly.
