"""Generate a realistic SIMULATED Alfido Tech Internship Funnel dataset (explicitly synthetic)."""

from pathlib import Path
import numpy as np
import pandas as pd


def sigmoid(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-x))


def generate_dataset() -> Path:
    rng = np.random.default_rng(42)
    n = 12000

    intern_ids = [f"ALF-2526-{i:05d}" for i in range(1, n + 1)]

    # Dates from 2025-01-01 to 2026-06-30 with seasonal intake peaks (Jan, May-Jun, Aug-Sep)
    all_days = pd.date_range("2025-01-01", "2026-06-30", freq="D")
    month_weights = {
        1: 1.45, 2: 0.90, 3: 0.85, 4: 0.95, 5: 1.55, 6: 1.65,
        7: 1.15, 8: 1.40, 9: 1.30, 10: 0.95, 11: 0.80, 12: 0.75,
    }
    w = np.array([month_weights[d.month] for d in all_days], dtype=float)
    w /= w.sum()
    applied_dates = pd.to_datetime(rng.choice(all_days, size=n, p=w))

    channels = ["AICTE Portal", "LinkedIn", "Campus Referral", "Instagram Reels", "Organic Search"]
    ch_p = [0.36, 0.28, 0.16, 0.12, 0.08]
    intake_channel = rng.choice(channels, size=n, p=ch_p)

    tracks = [
        "Data Analytics & BI", "Python Development", "Full-Stack Web Dev",
        "AI / Machine Learning", "UI/UX Design", "Cybersecurity",
    ]
    tr_p = [0.24, 0.22, 0.20, 0.16, 0.10, 0.08]
    track = rng.choice(tracks, size=n, p=tr_p)

    durations = ["45-Day Sprint", "2-Month Standard", "3-Month Capstone"]
    dur_p = [0.52, 0.30, 0.18]
    duration = rng.choice(durations, size=n, p=dur_p)

    edus = ["B.Tech / BE", "BCA / MCA", "B.Sc / M.Sc", "Other / Diploma"]
    edu_p = [0.54, 0.22, 0.16, 0.08]
    education = rng.choice(edus, size=n, p=edu_p)

    tiers = ["Tier-1", "Tier-2", "Tier-3"]
    tier_p = [0.34, 0.41, 0.25]
    city_tier = rng.choice(tiers, size=n, p=tier_p)

    prior_projects = rng.choice([0, 1, 2, 3, 4], size=n, p=[0.28, 0.34, 0.22, 0.11, 0.05])

    # Offer generation latency (hours): AICTE & high-season queues run slower
    base_hrs = rng.gamma(shape=2.2, scale=14.0, size=n) + np.where(intake_channel == "AICTE Portal", 14.0, 4.0)
    time_to_offer_hrs = np.round(np.clip(base_hrs, 2.0, 140.0), 1)

    # Stage 1: Offer Acceptance (strongly hurt by slow offer dispatch > 48 hrs)
    ch_offer_eff = {
        "Campus Referral": 0.65,
        "Organic Search": 0.45,
        "LinkedIn": 0.25,
        "AICTE Portal": 0.05,
        "Instagram Reels": -0.45,
    }
    offer_logit = (
        1.55
        - 0.032 * np.maximum(0, time_to_offer_hrs - 18.0)
        + np.array([ch_offer_eff[c] for c in intake_channel])
        + 0.12 * prior_projects
    )
    offer_accepted = rng.binomial(1, sigmoid(offer_logit))

    # Onboarding engagement signals (only active when offer accepted)
    mentor_prob = np.where(
        offer_accepted == 1,
        sigmoid(-0.15 + 0.35 * (np.isin(intake_channel, ["Campus Referral", "LinkedIn"]).astype(float)) + 0.12 * prior_projects),
        0.0,
    )
    mentor_attended = rng.binomial(1, mentor_prob)

    discord_days = np.where(
        offer_accepted == 1,
        np.clip(rng.poisson(lam=np.where(mentor_attended == 1, 9.5, 3.2)), 0, 30),
        0,
    )

    # Stage 2: Task 1 Submitted (huge lift from Mentor Session & Discord engagement)
    tr_diff = {
        "UI/UX Design": 0.30,
        "Data Analytics & BI": 0.22,
        "Python Development": 0.12,
        "Full-Stack Web Dev": -0.08,
        "AI / Machine Learning": -0.18,
        "Cybersecurity": -0.22,
    }
    t1_logit = (
        -0.95
        + 1.35 * mentor_attended
        + 0.13 * discord_days
        + 0.22 * prior_projects
        + np.array([tr_diff[t] for t in track])
        + np.where(duration == "3-Month Capstone", -0.20, 0.10)
    )
    task1_sub = np.where(offer_accepted == 1, rng.binomial(1, sigmoid(t1_logit)), 0)

    # Stage 3: Task 2 Submitted (conditional on Task 1)
    t2_logit = 0.25 + 0.75 * mentor_attended + 0.09 * discord_days + 0.15 * prior_projects
    task2_sub = np.where(task1_sub == 1, rng.binomial(1, sigmoid(t2_logit)), 0)

    # Stage 4: Task 3 Completed (Main Certificate Eligibility Threshold: 3 of 4 tasks)
    t3_logit = 0.15 + 0.65 * mentor_attended + 0.08 * discord_days + np.array([tr_diff[t] for t in track]) * 0.5
    task3_comp = np.where(task2_sub == 1, rng.binomial(1, sigmoid(t3_logit)), 0)

    # Stage 5: Optional Task 4 Bonus
    t4_logit = -0.75 + 0.55 * mentor_attended + 0.06 * discord_days + 0.18 * prior_projects
    task4_bonus = np.where(task3_comp == 1, rng.binomial(1, sigmoid(t4_logit)), 0)

    # First Task submission delay (days after offer acceptance)
    first_task_delay = np.where(
        task1_sub == 1,
        np.round(np.clip(rng.gamma(2.0, np.where(mentor_attended == 1, 2.2, 4.8)), 1.0, 28.0), 1),
        np.nan,
    )

    # Certification & Verification Fee / LOR Conversion (AICTE is mostly free/zero-fee verified; direct tracks pay nominal verification/LOR fee)
    cert_prob = np.where(
        task3_comp == 1,
        sigmoid(
            0.85
            + 0.55 * task4_bonus
            + np.where(intake_channel == "AICTE Portal", 0.55, 0.0)
            + np.where(intake_channel == "Campus Referral", 0.40, 0.0)
            - np.where(city_tier == "Tier-3", 0.18, 0.0)
        ),
        0.0,
    )
    certified = rng.binomial(1, cert_prob)

    fee_choices = np.where(
        certified == 0,
        0,
        np.where(
            intake_channel == "AICTE Portal",
            0,
            np.where(
                duration == "45-Day Sprint",
                199,
                np.where(duration == "2-Month Standard", 299, 499),
            ),
        ),
    )

    df = pd.DataFrame({
        "Intern_ID": intern_ids,
        "Applied_Date": applied_dates.strftime("%Y-%m-%d"),
        "Intake_Channel": intake_channel,
        "Track": track,
        "Cohort_Duration": duration,
        "Education_Level": education,
        "City_Tier": city_tier,
        "Prior_Projects": prior_projects.astype(float),
        "Time_To_Offer_Hrs": time_to_offer_hrs,
        "Offer_Accepted": offer_accepted,
        "Mentor_Session_Attended": mentor_attended,
        "Discord_Active_Days": discord_days,
        "First_Task_Delay_Days": first_task_delay,
        "Task_1_Submitted": task1_sub,
        "Task_2_Submitted": task2_sub,
        "Task_3_Completed": task3_comp,
        "Task_4_Bonus_Completed": task4_bonus,
        "Certified_LOR_Issued": certified,
        "Verification_Fee_INR": fee_choices,
    })

    # Inject realistic data hygiene imperfections for cleaning demonstration
    # 1. Mixed DD/MM/YYYY date strings in ~10% of rows
    date_idx = rng.choice(n, size=int(n * 0.10), replace=False)
    df.loc[date_idx, "Applied_Date"] = applied_dates[date_idx].strftime("%d/%m/%Y")

    # 2. Missing City_Tier (~4.5%) and Prior_Projects (~5.0%)
    df.loc[rng.choice(n, size=int(n * 0.045), replace=False), "City_Tier"] = np.nan
    df.loc[rng.choice(n, size=int(n * 0.050), replace=False), "Prior_Projects"] = np.nan

    # 3. Casing / whitespace inconsistencies (~2.5%)
    messy_tr = rng.choice(n, size=int(n * 0.025), replace=False)
    df.loc[messy_tr, "Track"] = df.loc[messy_tr, "Track"].replace({
        "Data Analytics & BI": "data analytics & bi ",
        "Python Development": "python dev",
        "Full-Stack Web Dev": "Full Stack Web",
    })
    messy_ch = rng.choice(n, size=int(n * 0.020), replace=False)
    df.loc[messy_ch, "Intake_Channel"] = df.loc[messy_ch, "Intake_Channel"].replace({
        "LinkedIn": "linkedin ",
        "AICTE Portal": "aicte portal",
    })

    # 4. Out-of-range Time_To_Offer_Hrs sensor glitches (~0.4%)
    glitch_idx = rng.choice(n, size=48, replace=False)
    df.loc[glitch_idx[:24], "Time_To_Offer_Hrs"] = -4.0
    df.loc[glitch_idx[24:], "Time_To_Offer_Hrs"] = 999.0

    # 5. Append ~140 exact duplicate submission rows
    dup_rows = df.sample(140, random_state=42)
    df = pd.concat([df, dup_rows], ignore_index=True).sample(frac=1.0, random_state=42).reset_index(drop=True)

    out_path = Path(__file__).parent / "data" / "alfido_internship_funnel.csv"
    df.to_csv(out_path, index=False)
    print(f"Generated SIMULATED dataset: {out_path} ({df.shape[0]:,} rows x {df.shape[1]} cols)")
    return out_path


if __name__ == "__main__":
    generate_dataset()
