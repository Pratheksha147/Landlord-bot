WhatsApp Tenancy Ledger Bot

An AI-powered WhatsApp assistant that converts tenant–landlord conversations into a structured digital tenancy ledger.

The system records rent payments, maintenance requests, and agreements and stores them as verifiable records to prevent disputes.

Instead of messy WhatsApp chats, the bot creates organized tenancy records that can later be used for dispute resolution or legal evidence.

Problem Statement

Tenant–landlord communication usually happens through WhatsApp messages, which are:

unstructured

difficult to track

easy to misinterpret

hard to use as legal evidence

This often leads to disputes regarding:

rent payments

maintenance responsibilities

verbal agreements

security deposit deductions

Our system solves this problem by converting WhatsApp conversations into structured tenancy records.

Solution Overview

The WhatsApp Tenancy Ledger Bot acts as a neutral mediator between tenant and landlord.

All communication passes through the bot, which:

records messages

detects events using AI

stores structured data in a database

generates tenancy reports

This creates a digital ledger of tenancy activities.

System Architecture
Tenant / Landlord
        │
        ▼
     WhatsApp
        │
        ▼
      Twilio
        │
        ▼
    Flask Backend
        │
        ▼
  AI Event Detection (OpenAI)
        │
        ▼
     Feature Engine
        │
        ▼
  Firebase Firestore Database
        │
        ▼
   Tenancy Ledger Records
Core Features
Virtual Tenancy Rooms

Users join a shared property room using commands.

Example:

join tenant ROOM_001
join landlord ROOM_001

This links both users to the same property ledger.

Rent Payment Tracking

Tenant sends:

Paid rent 5000

Flow:

Payment event detected

Stored as pending transaction

Landlord confirms payment

Ledger updated as confirmed

This prevents fake payment claims.

Maintenance Ticket System

Tenant reports issue:

issue: bathroom tap leaking

The system converts this message into a maintenance ticket and notifies the landlord.

Agreement Recording

Example message:

I will pay remaining 5000 by the 10th

The system detects and records it as a tenancy agreement entry.

Tenancy Summary

Users can request a complete tenancy report:

summary

The system generates a structured report containing:

rent payments

maintenance tickets

agreements

AI-Powered Features
AI Event Detection

Instead of rule-based keyword detection, the system uses OpenAI NLP models to classify messages into event types:

RENT_PAYMENT

MAINTENANCE

AGREEMENT

GENERAL

This improves accuracy and supports natural language messages.

OCR Payment Verification

Using EasyOCR, the system can extract payment details from screenshots.

Flow:

Tenant sends payment screenshot

Image processed using OCR

Text extracted from screenshot

Rent payment recorded automatically

Future Features

Planned enhancements include:

Security deposit dispute tracking

Court-ready evidence report generation

Dispute risk prediction

Multi-role property management (agents / NRI landlords)

AI-based lease clause analysis

Technology Stack

Backend
Python + Flask

Messaging API
Twilio WhatsApp API

Database
Firebase Firestore

Natural Language Processing
OpenAI API

OCR Engine
EasyOCR

Development Tools
ngrok (local tunneling)

Project Structure
tenancy-bot
│
├── app.py
├── firebase_config.py
├── ai_event_detector.py
├── ledger.py
├── ocr_engine.py
├── requirements.txt
└── README.md
Setup Instructions
1 Install Dependencies
pip install -r requirements.txt
2 Setup Firebase

Create a Firebase project

Enable Firestore database

Download service account credentials

Add them to firebase_config.py

3 Setup Twilio WhatsApp Sandbox

Create a Twilio account

Activate WhatsApp Sandbox

Set webhook URL to:

https://your-ngrok-url/webhook
4 Start Backend Server
python app.py
5 Start ngrok
ngrok http 5000

Copy the generated URL into Twilio webhook settings.

Example Commands

Join tenancy room:

join tenant ROOM_001
join landlord ROOM_001

Report maintenance:

issue: kitchen sink leaking

Record payment:

Paid rent 5000

Generate report:

summary
Future Vision

The system aims to evolve into a complete AI-powered tenancy management assistant capable of:

dispute prevention

automated documentation

legal evidence generation

smart property management

License

This project is developed for academic and research purposes.
