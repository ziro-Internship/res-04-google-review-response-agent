"""Premium ReviewAssist landing page and demo workspace selector."""

import json
from html import escape
from pathlib import Path

import streamlit as st

from app.auth import (
    authenticate,
    authentication_configured,
    register_user,
)
from app.reviews.repository import filter_reviews, get_review_statistics


PROJECT_ROOT = Path(__file__).resolve().parents[2]
RESTAURANTS_FILE = PROJECT_ROOT / "data" / "generated" / "restaurants.json"


LANDING_CSS = """
<style>
:root {
    --ra-navy: #17233b;
    --ra-blue: #2563eb;
    --ra-blue-dark: #174bb8;
    --ra-ink: #263650;
    --ra-muted: #66758a;
    --ra-line: #e4eaf2;
    --ra-soft: #f7f9fc;
}

.stApp {
    background: #ffffff !important;
}

.block-container {
    max-width: 1380px !important;
    padding: 0 2.2rem 4rem 2.2rem !important;
}

header[data-testid="stHeader"] {
    height: 0 !important;
    min-height: 0 !important;
    background: transparent !important;
}

header[data-testid="stHeader"] [data-testid="stToolbar"],
[data-testid="stDeployButton"] {
    display: none !important;
}

[data-testid="stStatusWidget"] {
    display: none !important;
}

[data-testid="stSidebar"] {
    display: none !important;
}

[data-testid="stSidebar"] * {
    display: none !important;
}

[data-testid="stSidebar"] .stButton > button {
    display: none !important;
}

[data-testid="stSidebar"] .stButton > button:hover {
    display: none !important;
}

[data-testid="stSidebar"] .stButton > button[kind="primary"] {
    display: none !important;
}

.ra-top-nav-wrap {
    position: sticky;
    top: 0;
    z-index: 30;
    margin: 0 0 8px;
    background: rgba(255, 255, 255, 0.96);
    border-bottom: 1px solid #edf1f6;
}

.ra-top-nav {
    max-width: 1380px;
    min-height: 64px;
    margin: 0 auto;
    display: grid;
    grid-template-columns: 230px 1fr auto;
    align-items: center;
    border-bottom: 1px solid #edf1f6;
}

.ra-top-links,
.ra-top-actions {
    display: flex;
    align-items: center;
}

.ra-top-links {
    justify-content: center;
    gap: 24px;
}

.ra-top-actions {
    justify-content: flex-end;
    gap: 8px;
}

.ra-top-link,
.ra-top-login,
.ra-top-demo {
    text-decoration: none;
}

.ra-top-link:link,
.ra-top-link:visited,
.ra-top-link:hover,
.ra-top-link:active,
.ra-top-login:link,
.ra-top-login:visited,
.ra-top-login:hover,
.ra-top-login:active,
.ra-top-demo:link,
.ra-top-demo:visited,
.ra-top-demo:hover,
.ra-top-demo:active {
    text-decoration: none;
}

.ra-top-link {
    color: #475569 !important;
    font-size: 13px;
    font-weight: 800;
    transition: color 0.2s ease;
    opacity: 1;
    filter: none;
}

.ra-top-link:hover,
.ra-top-link.active {
    color: #2563EB !important;
}

.ra-top-login,
.ra-top-demo {
    min-height: 43px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    border-radius: 9px;
    padding: 0 16px;
    font-size: 13px;
    font-weight: 850;
}

.ra-top-login {
    color: #172554 !important;
    background: #ffffff;
    border: 1px solid #cbd8ea;
    box-shadow: 0 3px 10px rgba(20, 40, 80, 0.025);
}

.ra-top-login:visited,
.ra-top-login:active {
    color: #172554 !important;
}

.ra-top-demo {
    color: #ffffff !important;
    background: var(--ra-blue);
    box-shadow: 0 8px 18px rgba(37, 99, 235, 0.16);
    transition: background 0.2s ease, transform 0.2s ease;
}

.ra-top-demo:hover {
    background: var(--ra-blue-dark);
    transform: translateY(-1px);
}

.ra-top-login:hover {
    color: var(--ra-blue);
    border-color: #aebfd8;
    background: #f8fafc;
}

.ra-brand {
    display: flex;
    align-items: center;
    color: var(--ra-navy);
    font-size: 20px;
    font-weight: 850;
    letter-spacing: -0.8px;
}

.ra-brand span {
    color: var(--ra-blue);
}

.ra-brand-mark {
    width: 40px;
    height: 40px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex: 0 0 40px;
    margin-right: 9px;
    border-radius: 11px;
    background: var(--ra-blue);
    color: #ffffff;
}

.ra-brand-mark svg {
    width: 21px;
    height: 21px;
}

.ra-eyebrow,
.ra-section-kicker {
    color: #1d4ed8;
    font-size: 10px;
    font-weight: 850;
    letter-spacing: 1.1px;
    text-transform: uppercase;
}

.ra-eyebrow {
    display: inline-flex;
    align-items: center;
    min-height: 34px;
    margin-bottom: 18px;
    border: 1px solid #d7e5fb;
    border-radius: 999px;
    padding: 7px 12px;
    background: #f7faff;
}

.ra-hero {
    min-height: 560px;
    display: grid;
    grid-template-columns: minmax(340px, 0.82fr) minmax(460px, 1.18fr);
    align-items: center;
    gap: 38px;
}

.ra-hero h1,
.ra-page-heading,
.ra-cta h2 {
    color: var(--ra-navy);
    letter-spacing: -3.2px;
}

.ra-hero h1 {
    max-width: 650px;
    margin: 0;
    font-size: clamp(44px, 5vw, 66px);
    line-height: 1.02;
}

.ra-hero h1 span,
.ra-page-heading span {
    color: var(--ra-blue);
}

.ra-hero-copy {
    max-width: 610px;
    margin: 22px 0 26px;
    color: #52627a;
    font-size: 15px;
    line-height: 1.78;
}

.ra-trust {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-top: 16px;
    color: #718096;
    font-size: 11px;
    font-weight: 700;
}

.ra-trust svg {
    width: 15px;
    height: 15px;
    color: #16843b;
}

.ra-page-heading {
    max-width: 760px;
    font-size: clamp(36px, 4vw, 52px);
    line-height: 1.06;
    margin: 0 0 12px;
}

.ra-page-copy {
    max-width: 680px;
    color: #64748b;
    font-size: 15px;
    line-height: 1.75;
    margin: 0 0 28px;
}

.ra-primary-action,
.ra-secondary-action {
    min-height: 48px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    border-radius: 9px;
    padding: 0 17px;
    font-size: 13px;
    font-weight: 850;
    text-decoration: none;
    transition: transform 0.2s ease, background 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
}

.ra-primary-action {
    color: #ffffff !important;
    background: #2563eb;
    border: 1px solid #2563eb;
    box-shadow: 0 10px 24px rgba(37, 99, 235, 0.18);
}

.ra-primary-action:visited,
.ra-primary-action:active {
    color: #ffffff !important;
}

.ra-primary-action:hover {
    background: #174bb8;
    border-color: #174bb8;
    transform: translateY(-1px);
    box-shadow: 0 14px 28px rgba(37, 99, 235, 0.24);
}

.ra-secondary-action {
    color: #172554 !important;
    background: #ffffff;
    border: 1px solid #cbd8ea;
    box-shadow: 0 4px 12px rgba(20, 40, 80, 0.035);
}

.ra-secondary-action:visited,
.ra-secondary-action:active {
    color: #172554 !important;
}

.ra-secondary-action:hover {
    color: #2563eb !important;
    background: #f8fafc;
    border-color: #aebfd8;
    transform: translateY(-1px);
}

.ra-preview {
    min-width: 0;
    width: 100%;
    background: #ffffff;
    border: 1px solid #dee6f0;
    border-radius: 18px;
    box-shadow: 0 24px 58px rgba(23, 43, 77, 0.12);
    overflow: hidden;
}

.ra-preview-bar,
.ra-large-bar {
    min-height: 54px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding: 9px 15px;
    border-bottom: 1px solid #edf1f6;
}

.ra-preview-title,
.ra-large-bar strong {
    color: var(--ra-navy);
    font-size: 12px;
    font-weight: 850;
}

.ra-demo-badge {
    color: #166534;
    background: #dcfce7;
    border-radius: 999px;
    padding: 6px 8px;
    font-size: 7.5px;
    font-weight: 850;
    text-transform: uppercase;
}

.ra-preview-body {
    display: grid;
    grid-template-columns: 105px 1fr;
    min-height: 420px;
}

.ra-preview-sidebar {
    background: #172b50;
    padding: 15px 9px;
}

.ra-preview-sidebar strong {
    display: block;
    color: #ffffff;
    font-size: 9px;
    margin: 0 6px 14px;
}

.ra-preview-nav {
    color: #b9c8dc;
    border-radius: 7px;
    padding: 7px;
    margin-bottom: 4px;
    font-size: 7.5px;
    font-weight: 750;
}

.ra-preview-nav.active {
    color: #ffffff;
    background: rgba(255, 255, 255, 0.11);
}

.ra-preview-content {
    min-width: 0;
    padding: 12px;
    background: #f8fafc;
}

.ra-data-note {
    color: #718096;
    background: #f1f5f9;
    border: 1px solid #e5ebf3;
    border-radius: 7px;
    padding: 6px 8px;
    margin-bottom: 7px;
    font-size: 7.5px;
    line-height: 1.5;
}

.ra-preview-stats,
.ra-large-stats {
    display: grid;
    gap: 6px;
}

.ra-preview-stats {
    grid-template-columns: repeat(4, minmax(0, 1fr));
}

.ra-large-stats {
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 9px;
}

.ra-preview-stat {
    min-height: 62px;
    background: #ffffff;
    border: 1px solid #e7edf5;
    border-radius: 8px;
    padding: 8px;
}

.ra-preview-stat-label {
    color: #8792a5;
    font-size: 6.5px;
    font-weight: 850;
    text-transform: uppercase;
}

.ra-preview-stat-value {
    color: var(--ra-navy);
    font-size: 15px;
    font-weight: 850;
    margin-top: 6px;
}

.ra-preview-grid {
    display: grid;
    grid-template-columns: 1.08fr 0.92fr;
    gap: 7px;
    margin-top: 7px;
}

.ra-preview-card {
    background: #ffffff;
    border: 1px solid #e7edf5;
    border-radius: 8px;
    padding: 9px;
}

.ra-preview-card h4 {
    color: var(--ra-navy);
    font-size: 8px;
    margin: 0 0 6px;
}

.ra-preview-review {
    border-top: 1px solid #edf1f6;
    padding: 6px 0;
}

.ra-preview-review:first-of-type {
    border-top: 0;
}

.ra-preview-review-head {
    display: flex;
    justify-content: space-between;
    gap: 5px;
}

.ra-preview-review-name {
    color: var(--ra-navy);
    font-size: 7.5px;
    font-weight: 850;
}

.ra-stars {
    color: #e7a523;
    font-size: 7.5px;
}

.ra-preview-review p {
    color: #64748b;
    font-size: 7px;
    line-height: 1.5;
    margin: 3px 0 0;
}

.ra-sentiment {
    display: grid;
    gap: 6px;
}

.ra-sentiment-row {
    display: grid;
    grid-template-columns: 43px 1fr 22px;
    align-items: center;
    gap: 4px;
    color: #64748b;
    font-size: 7.5px;
}

.ra-bar {
    height: 5px;
    background: #edf2f7;
    border-radius: 999px;
    overflow: hidden;
}

.ra-bar span {
    display: block;
    height: 100%;
    border-radius: 999px;
}

.ra-preview-draft {
    grid-column: 1 / -1;
    margin-top: 7px;
    min-height: 72px;
    background: #eef4ff;
    border: 1px solid #d9e6ff;
    border-radius: 8px;
    padding: 8px;
}

.ra-preview-draft h4 {
    color: var(--ra-navy);
    font-size: 8px;
    margin: 0;
}

.ra-preview-draft p {
    color: #52627a;
    font-size: 7.5px;
    line-height: 1.5;
    margin: 4px 0 6px;
}

.ra-status-badge {
    display: inline-flex;
    color: #92400e;
    background: #fef3c7;
    border-radius: 999px;
    padding: 5px 7px;
    font-size: 7.5px;
    font-weight: 850;
}

.ra-section {
    padding: 46px 0 30px;
}

.ra-grid-2,
.ra-grid-3,
.ra-grid-4 {
    display: grid;
    gap: 14px;
}

.ra-grid-2 {
    grid-template-columns: repeat(2, minmax(0, 1fr));
}

.ra-grid-3 {
    grid-template-columns: repeat(3, minmax(0, 1fr));
}

.ra-grid-4 {
    grid-template-columns: repeat(4, minmax(0, 1fr));
}

.ra-card,
.ra-workflow-card,
.ra-benefit-card {
    background: #ffffff;
    border: 1px solid #e2e8f2;
    border-radius: 14px;
    box-shadow: 0 10px 26px rgba(23, 43, 77, 0.035);
}

.ra-card,
.ra-benefit-card {
    min-height: 190px;
    padding: 20px;
}

.ra-card h3,
.ra-benefit-card h3,
.ra-workflow-card h3 {
    color: var(--ra-navy);
    font-size: 15px;
    margin: 14px 0 7px;
}

.ra-card p,
.ra-benefit-card p,
.ra-workflow-card p {
    color: #64748b;
    font-size: 12px;
    line-height: 1.72;
    margin: 0;
}

.ra-icon {
    width: 40px;
    height: 40px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    border-radius: 11px;
    background: #edf4ff;
    color: var(--ra-blue);
}

.ra-icon svg {
    width: 19px;
    height: 19px;
}

.ra-workflow-card {
    min-height: 145px;
    padding: 18px;
}

.ra-number {
    color: #9aa8ba;
    font-size: 10px;
    font-weight: 850;
    letter-spacing: 1px;
}

.ra-benefits-band {
    background: #172b50;
    border-radius: 18px;
    min-height: 470px;
    padding: 28px 32px 32px;
    box-shadow: 0 18px 42px rgba(23, 43, 77, 0.10);
}

.ra-benefits-kicker {
    display: inline-flex;
    align-items: center;
    min-height: 30px;
    border: 1px solid rgba(147, 197, 253, 0.30);
    border-radius: 999px;
    padding: 6px 10px;
    background: rgba(147, 197, 253, 0.12);
    color: #93c5fd;
    font-size: 10px;
    font-weight: 850;
    letter-spacing: 1px;
    text-transform: uppercase;
}

.ra-benefits-band h2,
.ra-benefits-title {
    color: #ffffff;
    font-size: 36px;
    font-weight: 850;
    letter-spacing: -2.4px;
    line-height: 1.08;
    margin: 12px 0 8px;
    padding: 4px 0;
    text-shadow: 0 3px 14px rgba(0, 0, 0, 0.16);
    opacity: 1;
    visibility: visible;
    display: block;
    filter: none;
}

.ra-benefits-band p {
    color: #dbe7f7;
    font-size: 15px;
    line-height: 1.7;
    opacity: 1;
    visibility: visible;
    filter: none;
}

.ra-benefits-band .ra-benefits-intro {
    color: #dbe7f7 !important;
    font-size: 15px !important;
    line-height: 1.7 !important;
    margin: 0 0 24px 0 !important;
    opacity: 1 !important;
    visibility: visible !important;
    display: block !important;
}

.ra-benefits-grid {
    width: 100%;
    margin-top: 18px;
}

.ra-benefit-card {
    min-height: 150px;
}

@media (max-width: 760px) {
    .ra-benefits-band {
        min-height: 0;
        padding: 24px 18px 20px;
    }

    .ra-benefits-band h2 {
        font-size: 30px;
        letter-spacing: -1.6px;
    }

    .ra-benefits-grid {
        margin-top: 16px;
    }
}

.ra-benefit-card {
    background: #ffffff;
    border: 1px solid #e4eaf3;
    border-color: #e4eaf3;
    min-height: 130px;
    box-shadow: 0 10px 24px rgba(9, 30, 66, 0.12);
    opacity: 1;
    filter: none;
}

.ra-benefit-card h3 {
    color: #172554;
    opacity: 1;
    filter: none;
}

.ra-benefit-card p {
    color: #52627a;
    opacity: 1;
    filter: none;
}

.ra-benefit-card .ra-icon {
    background: #edf4ff;
    color: #2563eb;
}

.ra-benefit-card * {
    opacity: 1;
    filter: none;
}

.ra-benefit-card:hover {
    transform: translateY(-2px);
    border-color: #cbd7e8;
    box-shadow: 0 14px 30px rgba(9, 30, 66, 0.16);
    transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
}

.ra-large-preview {
    background: #ffffff;
    border: 1px solid #dde6f1;
    border-radius: 18px;
    box-shadow: 0 20px 48px rgba(23, 43, 77, 0.09);
    overflow: hidden;
}

.ra-large-body {
    display: grid;
    grid-template-columns: 150px 1fr;
}

.ra-large-sidebar {
    background: #172b50;
    padding: 17px 11px;
}

.ra-large-sidebar div {
    color: #bbcae0;
    border-radius: 8px;
    padding: 9px 10px;
    margin-bottom: 4px;
    font-size: 10px;
}

.ra-large-sidebar .active {
    color: #ffffff;
    background: rgba(255, 255, 255, 0.11);
}

.ra-large-content {
    padding: 17px;
    background: #f8fafc;
}

.ra-large-grid {
    display: grid;
    grid-template-columns: 1.1fr 0.9fr;
    gap: 11px;
    margin-top: 11px;
}

.ra-large-card {
    background: #ffffff;
    border: 1px solid #e4eaf3;
    border-radius: 11px;
    padding: 13px;
}

.ra-large-card h4 {
    color: var(--ra-navy);
    font-size: 11px;
    margin: 0 0 9px;
}

.ra-review-row {
    display: grid;
    grid-template-columns: 1fr auto;
    gap: 8px;
    border-bottom: 1px solid #edf1f6;
    padding: 8px 0;
}

.ra-review-row:last-child {
    border-bottom: 0;
}

.ra-review-row strong {
    color: var(--ra-navy);
    font-size: 9px;
}

.ra-review-row p {
    color: #64748b;
    font-size: 8.5px;
    line-height: 1.55;
    margin: 4px 0 0;
}

.ra-risk-badge {
    height: fit-content;
    border-radius: 999px;
    padding: 5px 7px;
    font-size: 8px;
    font-weight: 850;
}

.ra-risk-high {
    color: #991b1b;
    background: #fee2e2;
}

.ra-risk-medium {
    color: #92400e;
    background: #fef3c7;
}

.ra-risk-low {
    color: #166534;
    background: #dcfce7;
}

.ra-draft {
    color: #52627a;
    background: #f8faff;
    border: 1px solid #e5ebf4;
    border-radius: 9px;
    padding: 10px;
    font-size: 9px;
    line-height: 1.65;
}

.ra-approval {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-top: 9px;
    color: #92400e;
    background: #fff8e6;
    border: 1px solid #f2dcaa;
    border-radius: 9px;
    padding: 8px 9px;
    font-size: 8.5px;
    font-weight: 850;
}

.ra-onboarding {
    min-height: calc(100vh - 150px);
    display: flex;
    align-items: flex-start;
    justify-content: center;
    margin-top: -34px;
    padding: 0 20px 36px;
    background:
        radial-gradient(circle at 50% 0%, rgba(37, 99, 235, 0.055), transparent 28rem),
        #ffffff;
}

.ra-onboarding-card {
    width: min(720px, calc(100vw - 40px));
    max-height: calc(100vh - 100px);
    overflow-y: auto;
    background: #ffffff;
    border: 1px solid #dde6f1;
    border-radius: 18px;
    box-shadow: 0 22px 52px rgba(23, 43, 77, 0.11);
    padding: 30px 34px 28px;
}

.ra-onboarding-brand {
    display: flex;
    align-items: center;
    color: #172554;
    font-size: 17px;
    font-weight: 850;
    letter-spacing: 1.2px;
    margin-bottom: 20px;
}

.ra-onboarding-brand span {
    color: #2563eb;
}

.ra-onboarding-brand-mark {
    width: 38px;
    height: 38px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    margin-right: 9px;
    border-radius: 10px;
    background: #2563eb;
    box-shadow: 0 8px 18px rgba(37, 99, 235, 0.18);
}

.ra-onboarding-brand-mark svg {
    width: 20px;
    height: 20px;
}

.ra-onboarding-card h1 {
    color: #172554;
    font-size: clamp(32px, 4.5vw, 40px);
    letter-spacing: -2.2px;
    line-height: 1.08;
    margin: 12px 0 6px;
}

.ra-onboarding-card p {
    max-width: 620px;
    color: #64748b;
    line-height: 1.72;
}

.ra-onboarding-badge {
    color: #2563eb;
    background: #eff6ff;
    border: 1px solid #dbeafe;
    border-radius: 999px;
    padding: 7px 10px;
    font-size: 10px;
    font-weight: 850;
    letter-spacing: 0.5px;
}

.ra-workspace-status {
    display: grid;
    grid-template-columns: 42px 1fr;
    align-items: center;
    gap: 12px;
    margin: 16px 0 18px;
    background: #eff6ff;
    border: 1px solid #dbeafe;
    border-radius: 13px;
    padding: 15px 16px;
}

.ra-workspace-status-icon {
    width: 42px;
    height: 42px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    border-radius: 11px;
    background: #2563eb;
    color: #ffffff;
}

.ra-workspace-status-icon svg {
    width: 21px;
    height: 21px;
}

.ra-workspace-status strong {
    display: block;
    color: #172554;
    font-size: 14px;
    margin-bottom: 4px;
}

.ra-workspace-status p {
    margin: 0;
    color: #64748b;
    font-size: 12px;
    line-height: 1.55;
}

.ra-onboarding-card [data-testid="stSelectbox"] label {
    color: #172554 !important;
    font-weight: 800;
}

.ra-onboarding-card [data-baseweb="select"] > div {
    min-height: 48px;
    border: 1px solid #bfdbfe !important;
    border-radius: 10px !important;
    background: #ffffff !important;
    box-shadow: 0 4px 14px rgba(37, 99, 235, 0.05);
}

.ra-login-shell {
    min-height: calc(100vh - 140px);
    display: grid;
    grid-template-columns: minmax(340px, 0.82fr) minmax(420px, 1.18fr);
    align-items: center;
    gap: 44px;
    padding: 38px 0 52px;
}

.ra-login-copy h1 {
    max-width: 620px;
    color: #172554;
    font-size: clamp(42px, 5vw, 62px);
    line-height: 1.04;
    letter-spacing: -3.2px;
    margin: 12px 0 18px;
}

.ra-login-copy p {
    max-width: 560px;
    color: #64748b;
    line-height: 1.75;
}

.ra-login-card {
    max-width: 500px;
    width: 100%;
    justify-self: end;
    background: #ffffff;
    border: 1px solid #dde6f1;
    border-radius: 18px;
    box-shadow: 0 22px 52px rgba(23, 43, 77, 0.11);
    padding: 32px;
}

.ra-login-card h2 {
    color: #172554;
    font-size: 26px;
    letter-spacing: -1.1px;
    margin: 0 0 8px;
}

.ra-login-card p {
    color: #64748b;
    line-height: 1.65;
}

.ra-login-card [data-testid="stTextInput"] input {
    min-height: 48px;
    background: #ffffff !important;
    color: #172554 !important;
    -webkit-text-fill-color: #172554 !important;
    border: 1px solid #bfdbfe !important;
    border-radius: 10px !important;
    box-shadow: 0 4px 14px rgba(37, 99, 235, 0.05);
}

.ra-login-card [data-testid="stTextInput"] label {
    color: #172554 !important;
    font-weight: 800;
}

.ra-login-demo-note {
    background: #eff6ff;
    border: 1px solid #dbeafe;
    border-radius: 11px;
    padding: 13px 14px;
    margin: 18px 0;
    color: #52627a;
    font-size: 12px;
    line-height: 1.55;
}

.ra-auth-hide-nav .ra-top-nav-wrap,
.ra-auth-hide-nav [data-testid="stSidebar"] {
    display: none !important;
}

.ra-auth-page .block-container {
    max-width: 1320px !important;
    min-height: 100vh;
    padding: 28px 28px 28px 28px !important;
}

.ra-auth-page [data-testid="stHorizontalBlock"] {
    min-height: calc(100vh - 56px);
    background: #ffffff;
    border: 1px solid #dde6f1;
    border-radius: 18px;
    box-shadow: 0 20px 54px rgba(23, 43, 77, 0.12);
    overflow: hidden;
}

.ra-auth-page [data-testid="stHorizontalBlock"] > div:first-child {
    min-height: calc(100vh - 56px);
    background:
        linear-gradient(180deg, rgba(23, 43, 77, 0.04), rgba(23, 43, 77, 0.34)),
        url("https://images.unsplash.com/photo-1436491865332-7a61a109cc05?auto=format&fit=crop&w=1200&q=88")
        center / cover no-repeat;
}

.ra-auth-page [data-testid="stHorizontalBlock"] > div:last-child {
    display: flex;
    align-items: center;
    padding: 36px 44px;
}

.ra-auth-form {
    width: 100%;
    max-width: 520px;
    margin: 0 auto;
}

.ra-auth-kicker {
    color: #2563eb;
    font-size: 11px;
    font-weight: 850;
    letter-spacing: 1.4px;
    text-transform: uppercase;
    margin-bottom: 14px;
}

.ra-auth-form h1 {
    max-width: 520px;
    color: #172554;
    font-size: clamp(38px, 4.1vw, 54px);
    line-height: 1.02;
    letter-spacing: -2.8px;
    margin: 0 0 14px;
}

.ra-auth-form h1 span {
    color: #2563eb;
}

.ra-auth-form-copy {
    color: #64748b;
    font-size: 14px;
    line-height: 1.72;
    margin: 0 0 24px;
}

.ra-auth-page [data-testid="stTextInput"] input {
    min-height: 50px;
    background: #ffffff !important;
    color: #172554 !important;
    -webkit-text-fill-color: #172554 !important;
    border: 1px solid #bfc8d4 !important;
    border-radius: 9px !important;
    box-shadow: none;
}

.ra-auth-page [data-testid="stTextInput"] input:focus {
    border-color: #2563eb !important;
    box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.10) !important;
}

.ra-auth-page [data-testid="stTextInput"] label,
.ra-auth-page [data-testid="stCheckbox"] label {
    color: #263650 !important;
    font-weight: 800;
}

.ra-auth-page [data-testid="stButton"] button {
    min-height: 50px;
    border-radius: 9px;
    font-weight: 850;
}

.ra-auth-page [data-testid="stButton"] button[kind="primary"] {
    background: #17233b !important;
    border: 1px solid #17233b !important;
    color: #ffffff !important;
}

.ra-auth-page [data-testid="stButton"] button[kind="primary"]:hover {
    background: #2563eb !important;
    border-color: #2563eb !important;
}

.ra-auth-divider {
    display: grid;
    grid-template-columns: 1fr auto 1fr;
    align-items: center;
    gap: 12px;
    color: #94a3b8;
    font-size: 12px;
    margin: 16px 0 10px;
}

.ra-auth-divider::before,
.ra-auth-divider::after {
    content: "";
    height: 1px;
    background: #dde5ef;
}

.ra-auth-switch {
    color: #64748b;
    text-align: center;
    font-size: 13px;
    margin: 12px 0 0;
}

.ra-auth-switch a,
.ra-auth-link {
    color: #172554 !important;
    font-weight: 850;
    text-decoration: underline;
}

.ra-onboarding .stButton > button {
    min-height: 46px;
    border: 0;
    border-radius: 10px;
    background: var(--ra-blue);
    color: #ffffff;
    font-weight: 850;
    box-shadow: 0 10px 24px rgba(37, 99, 235, 0.18);
    transition: transform 0.2s ease, background 0.2s ease;
}

.ra-onboarding .stButton > button:hover {
    background: var(--ra-blue-dark);
    color: #ffffff;
    transform: translateY(-1px);
}

@media (max-width: 1100px) {
    .ra-top-nav {
        grid-template-columns: 210px 1fr auto;
    }

    .ra-top-links {
        gap: 14px;
    }

    .ra-hero {
        grid-template-columns: 1fr;
    }

    .ra-preview {
        max-width: 760px;
        width: 100%;
    }

    .ra-grid-3,
    .ra-grid-4 {
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }
}

@media (max-width: 760px) {
    .block-container {
        padding: 1.2rem 1rem 4rem 1rem !important;
    }

    [data-testid="stHorizontalBlock"] {
        min-height: auto;
        grid-template-columns: 1fr;
    }

    [data-testid="stHorizontalBlock"] > div:first-child {
        min-height: 220px;
        border-radius: 18px 18px 0 0;
    }

    [data-testid="stHorizontalBlock"] > div:last-child {
        align-items: flex-start;
        padding: 28px 20px 32px;
    }

    .ra-auth-form h1 {
        font-size: 38px;
        letter-spacing: -2px;
    }

    .ra-top-nav-wrap {
        margin: -1.1rem 0 8px;
    }

    .ra-top-nav {
        grid-template-columns: 1fr auto;
        min-height: 64px;
    }

    .ra-top-links {
        display: none;
    }

    .ra-top-actions {
        gap: 5px;
    }

    .ra-top-login,
    .ra-top-demo {
        min-height: 40px;
        padding: 0 11px;
    }

    .ra-login-shell {
        grid-template-columns: 1fr;
        gap: 24px;
        padding-top: 24px;
    }

    .ra-login-card {
        justify-self: start;
    }

    .ra-onboarding {
        align-items: flex-start;
        padding: 18px 10px 38px;
    }

    .ra-onboarding-card {
        padding: 24px 18px;
    }

    .ra-onboarding-brand {
        margin-bottom: 20px;
    }

    .ra-workspace-status {
        grid-template-columns: 38px 1fr;
        padding: 13px;
    }

    [data-testid="stSidebar"] {
        border-right: 0 !important;
    }

    .ra-hero {
        gap: 30px;
    }

    .ra-hero h1 {
        font-size: 42px;
        letter-spacing: -2.4px;
    }

    .ra-preview-body,
    .ra-large-body {
        grid-template-columns: 1fr;
    }

    .ra-preview-sidebar,
    .ra-large-sidebar {
        display: none;
    }

    .ra-preview-stats,
    .ra-large-stats,
    .ra-preview-grid,
    .ra-large-grid,
    .ra-grid-2,
    .ra-grid-3,
    .ra-grid-4 {
        grid-template-columns: 1fr;
    }
}
</style>
"""


def _icon(name: str) -> str:
    icons = {
        "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10Z"/><path d="m9 12 2 2 4-4"/>',
        "analysis": '<path d="M3 3v18h18"/><path d="m7 16 4-5 4 3 5-7"/>',
        "sparkles": '<path d="m12 3-1.5 4.5L6 9l4.5 1.5L12 15l1.5-4.5L18 9l-4.5-1.5L12 3Z"/>',
        "alert": '<path d="M10.3 2.9 1.8 17a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 2.9a2 2 0 0 0-3.4 0Z"/><path d="M12 9v4M12 17h.01"/>',
        "voice": '<path d="M21 15a4 4 0 0 1-4 4H8l-5 3V7a4 4 0 0 1 4-4h10a4 4 0 0 1 4 4Z"/><path d="M8 9h8M8 13h5"/>',
        "approval": '<path d="M8 2h8l4 4v16H4V2h4Z"/><path d="M14 2v6h6"/><path d="m8 14 2 2 5-5"/>',
        "queue": '<rect width="18" height="18" x="3" y="3" rx="2"/><path d="M9 8h6M9 12h6M9 16h6M6 8h.01M6 12h.01M6 16h.01"/>',
        "restaurant": '<path d="M3 2v7c0 1.1.9 2 2 2h2a2 2 0 0 0 2-2V2M7 2v20M21 15V2a5 5 0 0 0-5 5v6c0 1.1.9 2 2 2h3Zm0 0v7"/>',
        "draft": '<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4Z"/>',
        "speed": '<path d="M12 14l4-4M3.5 19a9 9 0 1 1 17 0M12 14v-4"/>',
        "insight": '<path d="M9 18h6M10 22h4"/>',
        "control": '<circle cx="12" cy="12" r="10"/><path d="M12 8v4l3 2"/>',
    }
    return (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
        + icons[name]
        + "</svg>"
    )


def _logo() -> str:
    return (
        '<span class="ra-brand-mark">'
        '<svg viewBox="0 0 24 24" fill="none" stroke="white" '
        'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M21 15a4 4 0 0 1-4 4H8l-5 3V7a4 4 0 0 1 4-4h10a4 4 0 0 1 4 4Z"/>'
        '<path d="M8 9h8M8 13h5"/>'
        "</svg></span>"
    )


def _auth_landing_css() -> str:
    return LANDING_CSS.replace(".ra-auth-page ", "")


def _load_restaurants() -> list[dict]:
    if not RESTAURANTS_FILE.exists():
        return []
    try:
        records = json.loads(RESTAURANTS_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return []
    return [record for record in records if isinstance(record, dict)]


def _preview_reviews(restaurant_id: str) -> list[dict]:
    reviews = filter_reviews(restaurant_id=restaurant_id)
    return sorted(
        reviews,
        key=lambda review: str(review.get("review_date", "")),
        reverse=True,
    )[:3]


def _risk_label(review: dict) -> tuple[str, str]:
    text = str(review.get("review_text", "")).lower()
    serious_terms = (
        "plastic", "glass", "metal", "poison", "sick", "hygiene",
        "dirty", "cockroach", "contaminat", "mould",
    )
    if any(term in text for term in serious_terms):
        return "high", "High priority"
    if int(review.get("rating", 3) or 3) <= 2:
        return "medium", "Standard review"
    return "low", "Low priority"


def render_onboarding(restaurant_id: str) -> None:
    restaurants = _load_restaurants()
    options = (
        [
            (
                f'{record["restaurant_id"]} — {record["name"]}',
                record["restaurant_id"],
            )
            for record in restaurants
            if record.get("restaurant_id")
        ]
        if restaurants
        else [("REST001 — Deccan Spice House", "REST001")]
    )

    st.markdown(LANDING_CSS, unsafe_allow_html=True)
    st.markdown(
        """
        <div class="ra-onboarding">
            <div class="ra-onboarding-card">
                <div class="ra-onboarding-brand">
                    <span class="ra-onboarding-brand-mark">
                        <svg viewBox="0 0 24 24" fill="none" stroke="white"
                             stroke-width="1.8" stroke-linecap="round"
                             stroke-linejoin="round">
                            <path d="M21 15a4 4 0 0 1-4 4H8l-5 3V7a4 4 0 0 1 4-4h10a4 4 0 0 1 4 4Z"/>
                            <path d="M8 9h8M8 13h5"/>
                        </svg>
                    </span>
                    <span>REVIEWASSIST</span>
                </div>
                <span class="ra-onboarding-badge">RESTAURANT WORKSPACE</span>
                <h1>Welcome to ReviewAssist</h1>
                <p style="color:#2563eb;font-size:16px;font-weight:750;">
                    Explore Your Review Management Dashboard
                </p>
                <p>
                    Select a restaurant workspace to explore AI-powered review analysis,
                    personalized response drafts, and approval workflows.
                </p>
                <div class="ra-workspace-status">
                    <div class="ra-workspace-status-icon">
                        <svg viewBox="0 0 24 24" fill="none" stroke="white"
                             stroke-width="1.8" stroke-linecap="round"
                             stroke-linejoin="round">
                            <circle cx="12" cy="12" r="9"/>
                            <path d="m8 12 2.5 2.5L16 9"/>
                        </svg>
                    </div>
                    <div>
                        <strong>Your workspace is ready</strong>
                        <p>
                            Choose a restaurant workspace to experience smarter customer
                            feedback management with AI-powered insights and human-controlled responses.
                        </p>
                    </div>
                </div>
        """,
        unsafe_allow_html=True,
    )

    labels = [label for label, _ in options]
    selected_label = st.selectbox(
        "Restaurant",
        options=labels,
        key="landing_selected_restaurant_label",
    )
    selected_id = dict(options).get(selected_label, restaurant_id)

    if st.button("Continue to Dashboard →", type="primary", use_container_width=True):
        st.session_state.selected_restaurant_id = selected_id
        st.session_state.show_landing_page = False
        st.query_params.clear()
        st.rerun()

    if st.button("Back to Landing", use_container_width=True):
        st.query_params.clear()
        st.session_state.landing_view = "home"
        st.rerun()

    st.markdown("</div></div>", unsafe_allow_html=True)


def _top_nav(active_view: str) -> None:
    """Render the reference-style top navigation."""

    nav_items = [
        ("home", "Home"),
        ("how-it-works", "How It Works"),
        ("features", "Features"),
        ("preview", "Review Modes"),
        ("benefits", "Scorecard"),
    ]

    links = "".join(
        (
            f'<a class="ra-top-link{" active" if key == active_view else ""}" '
            f'href="?view={key}">{label}</a>'
        )
        for key, label in nav_items
    )

    st.markdown(
        f"""
        <div class="ra-top-nav-wrap">
            <nav class="ra-top-nav">
                <div class="ra-brand">{_logo()}Review<span>Assist</span></div>
                <div class="ra-top-links">{links}</div>
                <div class="ra-top-actions">
                    <a class="ra-top-login" href="?view=login">Log In</a>
                    <a class="ra-top-login" href="?view=signup">Sign Up</a>
                    <a class="ra-top-demo" href="?view=demo">Try Demo →</a>
                </div>
            </nav>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_login() -> None:
    """Render the demo login screen without authentication claims."""

    st.markdown(_auth_landing_css(), unsafe_allow_html=True)

    left, right = st.columns([1.02, 0.98], gap="medium")

    with left:
        st.markdown('<div style="width:100%;height:1px;"></div>', unsafe_allow_html=True)

    with right:
        st.markdown(
            """
            <div class="ra-auth-form">
                <div class="ra-auth-kicker">ReviewAssist Workspace</div>
                <h1>Your gateway to <span>better reviews</span></h1>
                <p class="ra-auth-form-copy">
                    Sign in to analyze customer feedback and manage
                    AI-powered response drafts with human approval.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        email = st.text_input(
            "Email",
            placeholder="manager@example.com",
            key="reviewassist_login_email",
        )
        show_password = st.checkbox(
            "Show password",
            key="reviewassist_login_show_password",
        )
        password = st.text_input(
            "Password",
            type="default" if show_password else "password",
            placeholder="********",
            key="reviewassist_login_password",
        )

        option_left, option_right = st.columns(2)
        with option_left:
            st.checkbox("Remember me", key="reviewassist_remember_me")
        with option_right:
            st.markdown(
                '<div style="text-align:right;padding-top:9px;">'
                '<a class="ra-auth-link" href="?view=login">Forgot password?</a>'
                '</div>',
                unsafe_allow_html=True,
            )

        if st.button(
            "Log In - Continue to Workspace",
            type="primary",
            use_container_width=True,
        ):
            email_value = email.strip()
            if not email_value:
                st.error("Enter your email address.")
            elif "@" not in email_value:
                st.error("Enter a valid email address.")
            elif not password:
                st.error("Enter your password.")
            elif authenticate(email_value, password):
                st.session_state.authenticated = True
                st.session_state.authenticated_email = email_value
                st.session_state.pop("reviewassist_login_password", None)
                st.query_params["view"] = "demo"
                st.rerun()
            else:
                st.error("Invalid email or password.")

        st.markdown('<div class="ra-auth-divider">Or</div>', unsafe_allow_html=True)
        if st.button("Sign in with Google", use_container_width=True):
            st.info("Google sign-in requires OAuth configuration.")

        st.markdown(
            '<p class="ra-auth-switch">'
            'New to ReviewAssist? '
            '<a href="?view=signup">Create an account</a>'
            '</p>',
            unsafe_allow_html=True,
        )


def render_signup() -> None:
    """Render secure local account registration."""

    st.markdown(_auth_landing_css(), unsafe_allow_html=True)

    left, right = st.columns([1.02, 0.98], gap="medium")

    with left:
        st.markdown('<div style="width:100%;height:1px;"></div>', unsafe_allow_html=True)

    with right:
        st.markdown(
            """
            <div class="ra-auth-form">
                <div class="ra-auth-kicker">Create ReviewAssist Account</div>
                <h1>Start managing <span>every review</span></h1>
                <p class="ra-auth-form-copy">
                    Create a secure demo account and enter the
                    restaurant review workspace.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        email = st.text_input(
            "Email",
            placeholder="manager@example.com",
            key="reviewassist_signup_email",
        )
        show_password = st.checkbox(
            "Show password",
            key="reviewassist_signup_show_password",
        )
        password = st.text_input(
            "Password",
            type="default" if show_password else "password",
            placeholder="Create a password",
            key="reviewassist_signup_password",
        )
        confirm_password = st.text_input(
            "Confirm password",
            type="default" if show_password else "password",
            placeholder="Repeat your password",
            key="reviewassist_signup_confirm_password",
        )

        if st.button(
            "Create Account",
            type="primary",
            use_container_width=True,
        ):
            email_value = email.strip()
            if not email_value:
                st.error("Enter your email address.")
            elif "@" not in email_value or "." not in email_value:
                st.error("Enter a valid email address.")
            elif len(password) < 8:
                st.error("Password must be at least 8 characters.")
            elif password != confirm_password:
                st.error("Passwords do not match.")
            else:
                success, result = register_user(email_value, password)
                if not success:
                    st.error(result)
                else:
                    st.session_state.authenticated = True
                    st.session_state.authenticated_email = result
                    st.session_state.pop("reviewassist_signup_password", None)
                    st.session_state.pop("reviewassist_signup_confirm_password", None)
                    st.query_params["view"] = "demo"
                    st.rerun()

        st.markdown('<div class="ra-auth-divider">Or</div>', unsafe_allow_html=True)
        if st.button("Sign up with Google", use_container_width=True):
            st.info("Google sign-up requires OAuth configuration.")

        st.markdown(
            '<p class="ra-auth-switch">'
            'Already have an account? '
            '<a href="?view=login">Log In</a>'
            '</p>',
            unsafe_allow_html=True,
        )


def render_landing_page(restaurant_id: str = "REST001") -> None:
    """Render the landing page and native navigation views."""

    st.markdown(LANDING_CSS, unsafe_allow_html=True)

    query_view = st.query_params.get("view", "")
    if query_view == "login":
        render_login()
        return
    if query_view == "signup":
        render_signup()
        return

    if query_view == "demo":
        _top_nav("demo")
        render_onboarding(restaurant_id)
        return

    if "landing_view" not in st.session_state:
        st.session_state.landing_view = "home"

    valid_views = {"home", "about", "features", "how-it-works", "benefits", "preview"}
    landing_view = (
        str(query_view)
        if str(query_view) in valid_views
        else st.session_state.landing_view
    )
    st.session_state.landing_view = landing_view

    _top_nav(landing_view)

    stats = get_review_statistics(restaurant_id)
    rating_counts = stats["rating_distribution"]
    total = stats["total_reviews"]
    positive = rating_counts[4] + rating_counts[5]
    negative = rating_counts[1] + rating_counts[2]
    neutral = max(total - positive - negative, 0)
    average = f"{stats['average_rating']:.2f}"
    recent_reviews = _preview_reviews(restaurant_id)

    positive_percent = round((positive / total) * 100) if total else 0
    neutral_percent = round((neutral / total) * 100) if total else 0
    negative_percent = round((negative / total) * 100) if total else 0

    selected_restaurant = next(
        (
            item
            for item in _load_restaurants()
            if str(item.get("restaurant_id", "")).upper() == restaurant_id.upper()
        ),
        {},
    )
    restaurant_name = str(selected_restaurant.get("name", "Deccan Spice House"))

    hero_reviews_html = "".join(
        (
            '<div class="ra-preview-review">'
            '<div class="ra-preview-review-head">'
            f'<div class="ra-preview-review-name">{escape(str(review.get("reviewer_name", "Customer")))}</div>'
            f'<span class="ra-stars">{"★" * int(review.get("rating", 0) or 0)}</span>'
            "</div>"
            f'<p>{escape(str(review.get("review_text", ""))[:92])}</p>'
            "</div>"
        )
        for review in recent_reviews
    )

    if landing_view == "home":
        st.markdown(
            f"""
            <div class="ra-hero">
                <div>
                    <div class="ra-eyebrow">AI-Powered Restaurant Review Management</div>
                    <h1>Every Review Matters. <span>Every Response Should.</span></h1>
                    <p class="ra-hero-copy">
                        Turn customer feedback into meaningful action. ReviewAssist analyzes
                        customer reviews, understands sentiment, detects critical complaints,
                        and creates personalized responses aligned with your restaurant's brand voice.
                    </p>
                    <div>
                        <a class="ra-primary-action" href="?view=demo">Open Dashboard &nbsp;→</a>
                        &nbsp;
                        <a class="ra-secondary-action" href="?view=features">Explore Features</a>
                    </div>
                    <div class="ra-trust">{_icon("shield")} AI-powered insights. Human-controlled responses.</div>
                </div>
                <aside class="ra-preview" aria-label="ReviewAssist synthetic dashboard preview">
                    <div class="ra-preview-bar">
                        <div class="ra-preview-title">Review Management</div>
                        <div class="ra-demo-badge">Synthetic demo</div>
                    </div>
                    <div class="ra-preview-body">
                        <div class="ra-preview-sidebar">
                            <strong>ReviewAssist</strong>
                            <div class="ra-preview-nav active">Overview</div>
                            <div class="ra-preview-nav">Review Queue</div>
                            <div class="ra-preview-nav">AI Analysis</div>
                            <div class="ra-preview-nav">Approvals</div>
                        </div>
                        <div class="ra-preview-content">
                            <div class="ra-data-note">Illustrative preview using the existing synthetic mock dataset.</div>
                            <div class="ra-preview-stats">
                                <div class="ra-preview-stat"><div class="ra-preview-stat-label">Synthetic Total</div><div class="ra-preview-stat-value">{total}</div></div>
                                <div class="ra-preview-stat"><div class="ra-preview-stat-label">Synthetic Positive</div><div class="ra-preview-stat-value">{positive}</div></div>
                                <div class="ra-preview-stat"><div class="ra-preview-stat-label">Synthetic Negative</div><div class="ra-preview-stat-value">{negative}</div></div>
                                <div class="ra-preview-stat"><div class="ra-preview-stat-label">Average Rating</div><div class="ra-preview-stat-value">{average}</div></div>
                            </div>
                            <div class="ra-preview-grid">
                                <div class="ra-preview-card"><h4>Recent Synthetic Reviews</h4>{hero_reviews_html}</div>
                                <div class="ra-preview-card">
                                    <h4>Sentiment Distribution</h4>
                                    <div class="ra-sentiment">
                                        <div class="ra-sentiment-row"><span>Positive</span><div class="ra-bar"><span style="width:{positive_percent}%;background:#22c55e;"></span></div><strong>{positive_percent}%</strong></div>
                                        <div class="ra-sentiment-row"><span>Neutral</span><div class="ra-bar"><span style="width:{neutral_percent}%;background:#94a3b8;"></span></div><strong>{neutral_percent}%</strong></div>
                                        <div class="ra-sentiment-row"><span>Negative</span><div class="ra-bar"><span style="width:{negative_percent}%;background:#ef4444;"></span></div><strong>{negative_percent}%</strong></div>
                                    </div>
                                </div>
                                <div class="ra-preview-draft">
                                    <h4>Illustrative AI Draft</h4>
                                    <p>Thank you for sharing your feedback. We appreciate the details you provided and will use them to improve the guest experience.</p>
                                    <span class="ra-status-badge">Manager review · Mock only</span>
                                </div>
                            </div>
                        </div>
                    </div>
                </aside>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    if landing_view == "about":
        st.markdown(
            """
            <div class="ra-section">
                <div class="ra-eyebrow">About ReviewAssist</div>
                <h1 class="ra-page-heading">Smarter Review Management. <span>Better Customer Relationships.</span></h1>
                <p class="ra-page-copy">
                    Restaurant teams receive feedback across many reviews, often with different needs
                    and levels of urgency. Owners need to understand sentiment, recognize serious
                    concerns and respond consistently.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(
            """
            <div class="ra-grid-4">
                <div class="ra-workflow-card"><div class="ra-icon">01</div><h3>Select Restaurant</h3><p>Choose a synthetic restaurant workspace.</p></div>
                <div class="ra-workflow-card"><div class="ra-icon">02</div><h3>Analyze Feedback</h3><p>Identify sentiment, topics and risks.</p></div>
                <div class="ra-workflow-card"><div class="ra-icon">03</div><h3>Generate Draft</h3><p>Use brand guidelines to prepare a response.</p></div>
                <div class="ra-workflow-card"><div class="ra-icon">04</div><h3>Human Review</h3><p>Managers approve permitted mock actions.</p></div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    if landing_view == "features":
        st.markdown(
            """
            <div class="ra-section">
                <div class="ra-eyebrow">Product Capabilities</div>
                <h1 class="ra-page-heading">Everything You Need to <span>Manage Customer Feedback</span></h1>
                <p class="ra-page-copy">Purpose-built tools for understanding reviews, drafting thoughtful replies and keeping important decisions human-controlled.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        features = [
            ("analysis", "Intelligent Review Analysis", "Identify positive, neutral and negative sentiment across customer feedback."),
            ("sparkles", "AI Response Generation", "Create personalized drafts based on the customer's actual review and context."),
            ("alert", "Smart Risk Detection", "Escalate food-safety and hygiene complaints for human attention."),
            ("voice", "Restaurant-Specific Brand Voice", "Retrieve brand guidelines with RAG for consistent communication."),
            ("approval", "Human Approval Workflow", "Managers review and approve permitted mock actions."),
            ("queue", "Centralized Review Management", "Search, filter and manage synthetic customer reviews."),
        ]
        cards = "".join(
            f'<div class="ra-card"><div class="ra-icon">{_icon(icon)}</div><h3>{escape(title)}</h3><p>{escape(description)}</p></div>'
            for icon, title, description in features
        )
        st.markdown(f'<div class="ra-grid-3">{cards}</div>', unsafe_allow_html=True)
        return

    if landing_view == "how-it-works":
        st.markdown(
            """
            <div class="ra-section">
                <div class="ra-eyebrow">How It Works</div>
                <h1 class="ra-page-heading">From Customer Feedback to <span>Meaningful Responses</span></h1>
                <p class="ra-page-copy">A clear workflow from restaurant context to a carefully reviewed response draft.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        steps = [
            ("01", "Select Your Restaurant", "Choose a restaurant from the available synthetic demo workspaces."),
            ("02", "Analyze Customer Reviews", "Identify sentiment, understand feedback and detect potential risks."),
            ("03", "Generate Personalized Responses", "Retrieve brand guidelines and prepare a relevant response draft."),
            ("04", "Review and Approve", "Managers review drafts and explicitly approve permitted mock actions."),
        ]
        cards = "".join(
            f'<div class="ra-workflow-card"><div class="ra-number">{number}</div><h3>{escape(title)}</h3><p>{escape(description)}</p></div>'
            for number, title, description in steps
        )
        st.markdown(f'<div class="ra-grid-4">{cards}</div>', unsafe_allow_html=True)
        return

    if landing_view == "benefits":
        benefits = [
            ("speed", "Save Response-Writing Time", "Spend less effort converting feedback into clear, useful drafts."),
            ("insight", "Understand Sentiment Faster", "See positive, neutral and negative patterns across reviews."),
            ("alert", "Detect Serious Complaints", "Flag food-safety and hygiene concerns for immediate human review."),
            ("voice", "Preserve Brand Consistency", "Use retrieved guidelines to maintain communication style."),
            ("control", "Keep Humans in Control", "Let managers decide before sensitive mock actions proceed."),
            ("queue", "Organize Customer Feedback", "Keep review details and draft responses together."),
        ]
        cards = "".join(
            (
                '<div class="ra-benefit-card">'
                f'<div class="ra-icon">{_icon(icon)}</div>'
                f'<h3>{escape(title)}</h3>'
                f'<p>{escape(description)}</p>'
                '</div>'
            )
            for icon, title, description in benefits
        )
        st.markdown(
            (
                '<div class="ra-benefits-band">'
                '<div class="ra-benefits-kicker">Why ReviewAssist</div>'
                '<div class="ra-benefits-title" style="color:#ffffff!important;opacity:1!important;'
                'visibility:visible!important;font-weight:850!important;'
                'text-shadow:0 3px 14px rgba(0,0,0,.18)!important;">'
                'More Than Automated Replies. Intelligent Review Management.'
                '</div>'
                '<p class="ra-benefits-intro">'
                '<strong style="color:#ffffff!important;opacity:1!important;">AI handles analysis and drafting.</strong> '
                '<span style="color:#dbe7f7!important;opacity:1!important;">Humans retain control over important decisions.</span>'
                '</p>'
                f'<div class="ra-grid-3 ra-benefits-grid">{cards}</div>'
                '</div>'
            ),
            unsafe_allow_html=True,
        )
        return

    preview_reviews_html = ""
    for review in _preview_reviews(restaurant_id):
        rating = int(review.get("rating", 0) or 0)
        risk_class, risk_label = _risk_label(review)
        preview_reviews_html += (
            '<div class="ra-review-row">'
            f'<div><strong>{escape(str(review.get("reviewer_name", "Customer")))} · {"★" * rating}</strong>'
            f'<p>{escape(str(review.get("review_text", ""))[:145])}</p></div>'
            f'<span class="ra-risk-badge ra-risk-{risk_class}">{escape(risk_label)}</span>'
            "</div>"
        )

    st.markdown(
        f"""
        <div class="ra-section">
            <div class="ra-eyebrow">Product Preview</div>
            <h1 class="ra-page-heading">One Workspace for <span>Your Review Management</span></h1>
            <p class="ra-page-copy">Synthetic demonstration of the existing ReviewAssist dashboard experience.</p>
            <div class="ra-large-preview">
                <div class="ra-large-bar">
                    <strong>{escape(restaurant_name)} · Synthetic Customer Feedback</strong>
                    <span class="ra-demo-badge">Synthetic demo</span>
                </div>
                <div class="ra-large-body">
                    <aside class="ra-large-sidebar">
                        <div class="active">Overview</div>
                        <div>Review Queue</div>
                        <div>AI Analysis</div>
                        <div>Approvals</div>
                    </aside>
                    <div class="ra-large-content">
                        <div class="ra-large-stats">
                            <div class="ra-preview-stat"><div class="ra-preview-stat-label">Synthetic Total</div><div class="ra-preview-stat-value">{total}</div></div>
                            <div class="ra-preview-stat"><div class="ra-preview-stat-label">Average Rating</div><div class="ra-preview-stat-value">{average}</div></div>
                            <div class="ra-preview-stat"><div class="ra-preview-stat-label">Synthetic Positive</div><div class="ra-preview-stat-value">{positive}</div></div>
                        </div>
                        <div class="ra-data-note">Statistics and review rows come from the existing synthetic mock dataset.</div>
                        <div class="ra-large-grid">
                            <div class="ra-large-card"><h4>Synthetic Review Queue</h4>{preview_reviews_html}</div>
                            <div class="ra-large-card">
                                <h4>Illustrative AI Response</h4>
                                <div class="ra-draft">Thank you for bringing this to our attention. We appreciate your feedback and take your experience seriously. Your concern will be reviewed before a response is prepared.</div>
                                <div class="ra-approval"><span>Human Approval</span><span>Mock Pending</span></div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
