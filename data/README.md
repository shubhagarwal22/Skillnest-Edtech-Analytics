# SkillNest Learning — Raw Dataset Dictionary

All 9 relational CSV tables live under `data/raw/` and cover 2024–2025 EdTech platform operations.

| File | Primary Key | Foreign Keys | Description |
|---|---|---|---|
| `learners.csv` | `learner_id` | — | Learner demographics, geography, device & acquisition channel |
| `instructors.csv` | `instructor_id` | — | Instructor profiles, expertise, ratings & revenue share % |
| `courses.csv` | `course_id` | `instructor_id` | Course catalogue, format, pricing, duration & update dates |
| `marketing_campaigns.csv` | `campaign_id` | — | Campaign budgets, impressions, clicks, enrollments & attributed revenue |
| `enrollments.csv` | `enrollment_id` | `learner_id`, `course_id`, `campaign_id` | Core transaction ledger with GST, discounts, status & progress |
| `payments.csv` | `payment_id` | `enrollment_id` | Payment capture status, method, EMI tenure, gateway fees & refunds |
| `learning_sessions.csv` | `session_id` | `enrollment_id`, `learner_id` | Session-level engagement, video/quiz activity & scores |
| `course_reviews.csv` | `review_id` | `enrollment_id`, `learner_id`, `course_id` | Ratings and bilingual English/Hinglish review text |
| `support_tickets.csv` | `ticket_id` | `learner_id`, `enrollment_id` | Support category, team, FRT, resolution time & CSAT scores |

*Note:* The largest file (`learning_sessions.csv`, ~17.9 MB) is within GitHub's standard 25 MB web-upload limit and 100 MB Git push limit.
