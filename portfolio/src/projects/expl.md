# Expanded Learning Attendance Tracker

## Summary

Attendance tracking and reporting system for Safe Passages' Expanded Learning (ExpL) program. It consolidates attendance data for all associated schools from Aeries into Zoho Analytics for per-school, per-demographic (grade, ethnicity, race), and overall program reporting.

## Context

ExpL is a program organized by Safe Passages that provides afterschool programming to disenfranchised public schools in Alameda County, including homework help, additional classwork, social-emotional learning activities, and additional monitored recess.

The data is compiled into a suite of CSV files via a Python script. These files are uploaded to a Zoho Creator app, whose forms and data are then linked to a Zoho Analytics app for querying, visualizations, and dashboard deliverables with dynamic filtering and metrics of interest.

## Design constraints

- **Compliance:** The data is protected by FERPA. All data that reaches Zoho Creator is aggregate data with no PII on any students.
- **Data entry model:** Currently, one person (the data scientist) runs the script and uploads the data to the Creator app.
- **Maintainability after handoff:** Zoho was chosen as the data hub because it is low-code, widely known within the organization, and can send emails based on the data entered.
- **Rollout:** All schools served are in the system, except Melrose grades 6-8, due to a delay in data access on the part of OUSD.

## Ingestion and storage

**Source data.** Data is sourced from Aeries, which is the system where attendance is originally entered. A Python script automates the data aggregation, notably without an API, because OUSD has been silent on whether we are even allowed to obtain access to one. The output is a directory of CSV files, which are uploaded to Zoho Creator, where batch workflows trigger data checks. Zoho Analytics syncs its data with Creator once a day at 12 AM. The script and upload are run once a week.

**Table structure.** Six tables are output on each run:

| # | Table | Contents |
| --- | --- | --- |
| 1 | `session_days` | Each school's attendance per day, per program (there are sub-programs within ExpL), plus a unique ID generated from the school-date combination |
| 2 | `attendance_by_grade` | Per-grade attendance breakdown for each School-Date ID |
| 3 | `attendance_by_ethnicity` | Per-ethnicity/race attendance breakdown for each School-Date ID |
| 4 | `race_codes` | Race code-definition value pairs for each school |
| 5 | `school_day_codes` | School-day codes for each school |
| 6 | `enrollment` | ExpL enrollment and absences per School-Date ID (absences count only absent students who are enrolled in the program) |

**Linking logic.** Attendance records are tied to a school and a date through the School-Date ID. All standard per-school breakdowns and overall trends can be built from `session_days` alone. The grade, ethnicity, and enrollment tables are each joined to it on School-Date ID.

## Reporting

### Cross-school comparison reports

- **Attendance by school over time.** A date vs. attendance chart for each school, built from `session_days`.
- **ADA by school over time.** A date vs. ADA (Average Daily Attendance) chart for each school, built from `session_days` and an aggregate formula.

### Enrollment

*Filterable by school.*

- **Attendance vs. enrollment over time.** A date vs. attendance chart, built by joining `session_days` and `enrollment`.
- **Attendance vs. adjusted enrollment over time.** A date vs. attendance chart adjusted for enrolled students who were absent from the school day, built by joining `session_days` and `enrollment`.

### ADA

*Filterable by school.*

- **ADA per week.** A date vs. ADA chart showing average attendance per week, built from `session_days` and an aggregate formula.
- **Fiscal year ADA.** Average attendance over the fiscal year (Jan-Dec).
- **School year ADA.** Average attendance over the school year (Aug-May).

### Demographic

*Filterable by school.*

- **Attendance by grade over time.** A date vs. attendance chart, built by joining `attendance_by_grade` with `session_days`.
- **Attendance by race over time.** A date vs. attendance chart, built by joining `attendance_by_ethnicity` with `session_days` and `race_codes`.
- **Attendance by ethnicity (Hispanic or Latino).** A date vs. attendance chart, built by joining `attendance_by_ethnicity` with `session_days`.

## Future Considerations

ADA is the metric given the most weight within the organization and by OUSD. It is valid, but it does not account for the size of a school's population, which makes it a poor basis for comparing schools to each other or to a standard threshold. A future goal is to raise this comparison problem with management to see whether a proportional ADA would be of interest.
