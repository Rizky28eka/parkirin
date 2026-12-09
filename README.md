<div align="right">

**English** · [Bahasa Indonesia](README.id.md)

</div>

# Parkirin: automated parking with licence-plate recognition and live capacity

[![MQTT](https://img.shields.io/badge/MQTT-660066?style=flat-square&logo=mqtt&logoColor=white)](#tech-stack)
[![ESP32](https://img.shields.io/badge/ESP32-E7352C?style=flat-square&logo=espressif&logoColor=white)](#tech-stack)
[![Go](https://img.shields.io/badge/Go-00ADD8?style=flat-square&logo=go&logoColor=white)](#tech-stack)
[![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)](#tech-stack)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=flat-square&logo=postgresql&logoColor=white)](#tech-stack)
[![SvelteKit](https://img.shields.io/badge/SvelteKit-FF3E00?style=flat-square&logo=svelte&logoColor=white)](#tech-stack)

Parkirin reads licence plates at the entry and exit gates, calculates the fee and shows the remaining lot capacity live. A camera at the gate captures the vehicle, an edge worker detects and reads the plate, and the server records the entry or exit and tells the barrier to open. When a reading is doubtful an attendant corrects it on screen, and the barrier never opens on its own for such a reading. A dashboard shows capacity, revenue and vehicle history. It is built as a complete computer-vision and IoT thesis project, so every stage can be measured and defended.

**Product form:** gate hardware (camera, edge device, ESP32 barrier controller), a Go data service, a SvelteKit web dashboard for managers and attendants, and a thesis documentation pack.

## Table of contents

- [Background](#background)
- [Roles and permissions](#roles-and-permissions)
- [Features](#features)
- [Benefits](#benefits)
- [Design reference](#design-reference)
- [Architecture](#architecture)
- [Tech stack](#tech-stack)
- [Data model](#data-model)
- [Key flows](#key-flows)
- [Security and reliability](#security-and-reliability)
- [Testing](#testing)
- [Development phases](#development-phases)
- [Customization](#customization)
- [Status](#status)
- [Getting started](#getting-started)
- [Author](#author)

## Background

Manual parking uses paper tickets: long queues, lost tickets and revenue leakage that is hard to trace. Managers do not know how many slots are taken, and an attendant's tally at shift end cannot be checked against anything. A student also needs a project that combines computer vision, hardware and databases with real, repeatable testing.

Plate reading can be measured clearly: accuracy per lighting condition, distance and angle, and error per character. The combination of a model, a gate device and fee rules gives broad thesis material, and the same system is useful to a real lot owner.

## Roles and permissions

One client per installation, not multi-tenant. Roles are access control inside one parking business, enforced on the server. Hiding a menu in the dashboard is never the control.

| Role | Who | Can | Cannot |
| --- | --- | --- | --- |
| **Admin** | The owner or the technical person of the lot | Everything: tariffs, areas and slots, devices and their keys, users, thresholds, retention, backups, audit log view | Delete or edit the audit log |
| **Manager** | The lot manager | View live capacity, all visits, revenue and peak-hour reports, manage subscriptions, approve fee waivers and lost-ticket cases, review plate corrections and manual openings, export | Change tariffs or thresholds, manage users and devices |
| **Gate attendant** | Staff at the gate booth | See the correction queue, correct a plate with a reason, confirm a mismatch, take cash, issue a lost-ticket or emergency ticket, open the barrier manually with a note, close their own shift | See revenue reports, change fees, see other attendants' shifts, edit subscriptions |
| **Device** (service account) | The edge worker and the ESP32 of one gate | Post a gate event, receive barrier commands for its own gate, send a heartbeat | Read any dashboard data, send commands to another gate |
| **Driver** (no login) | Anyone entering or leaving | Receives a printed receipt or QR ticket | Access the system |

Sensitive actions (manual barrier opening, plate correction, fee waiver, lost-ticket settlement, subscription change) require a reason and are always written to the audit log with who, what, why and when.

## Features

**Gate and recognition**
- Vehicle presence detection (loop or camera trigger), plate localisation and character reading with a confidence score per character and per plate.
- The plate confidence is the lowest character confidence, so one doubtful character holds the plate back. Readings below the configured threshold go to the attendant correction queue; the barrier does not open automatically.
- Several frames per vehicle are read and a vote is taken; the best frame is stored as evidence.
- Plate normalisation (spaces, the letters O and 0, I and 1, region code, trailing letters) so the same plate is matched whichever way it was read; a correction that fixes a repeated misread can be added to a known-confusion list.
- Entry and exit plates are matched; on a mismatch or no matching open visit the vehicle is flagged for the attendant, and the barrier waits.
- A second vehicle tailgating through an open barrier is detected by the presence sensor and raises an alert instead of a silent free exit.
- Anti-passback: a plate already inside cannot enter again until it exits or an attendant resolves the earlier visit.
- Emergency mode when the camera, the edge device or the network fails: a printed QR ticket is issued, and the barrier can be opened manually with a mandatory note. The events are queued and reconciled when service returns.

**Fees and transactions**
- An hourly fee with a first-hour rate, a daily maximum, and different rates for two-wheelers and four-wheelers; rounding to the started hour by a configured policy and an optional grace period at the start.
- Monthly subscriptions: a registered plate (or several plates for one subscriber) enters and exits without charge; an expired subscription falls back to the normal rate, and the fee is computed from the visit start.
- Cash and QRIS payment through an adapter; the QRIS notification is signature-verified and idempotent, and a pending QRIS can be switched to cash by the attendant.
- Lost ticket and unreadable plate: a fixed fee or the daily maximum by policy, with the manager's approval for a waiver and an identity note.
- Overnight and multi-day stays are flagged when they pass the stay limit; the manager decides on a flag, the system does not tow or fine by itself.
- Receipts can be printed or shown as a QR; a reprint is marked as a copy.
- Free-exit window (for example a driver who turns around within a few minutes), configured per lot.

**Capacity and monitoring**
- Occupied and remaining slot counts per area from entry and exit records, with manual correction (and a reason) when the physical count disagrees.
- A capacity board at the gate and on the dashboard, updated live; a "full" state that can optionally stop issuing entry tickets.
- Reserved sections for subscribers, so that public capacity and subscriber capacity are counted separately.
- Alerts: capacity nearly full, barrier stuck open or closed, camera down, a device that missed its heartbeats, and an exit without a matching entry.

**Reporting**
- Revenue by day, hour, vehicle type and payment method; vehicle counts and peak-hour reports; average stay; export to CSV and PDF.
- Attendant cash reconciliation per shift: expected cash from visits against the counted cash, with the variance recorded.
- An audit log of all manual openings, plate corrections, waivers and configuration changes, filtered by user, action and date.

**Administration**
- Device registration for each gate with its own key, revocable; a revoked device is refused at its next message.
- Photo retention policy: evidence photos are deleted after a set number of days unless attached to an open dispute.
- Daily backup with retention and a documented restore.

**Thesis documentation pack:** accuracy test protocol (day, night, rain, angle, distance, dirty and bent plates), character error tables, gate latency from detection to barrier command, comparison of the two reading paths, and the barrier circuit schematic.

## Benefits

**For the student (thesis author):** a complete system from camera to report, with accuracy tests that can be defended and repeated.

**For the lot owner:** the revenue leak from lost or reused tickets is closed, capacity and income are known live, and every manual override leaves a trace.

**For drivers:** faster entry and exit without paper tickets, and a clear way out when the camera cannot read the plate.

## Design reference

Follows two images. First `../../refrensi-design/web/dashboard/dashboard-auto-ultimate-car-rental.png`: a clean white layout with an icon-and-text sidebar (Home, Vehicles, Notes, Favourites, Recents, Notifications, Chat), a side filter panel with option chips (Any, Per day, Per hour), an "Available now only" toggle, a price-range histogram with two handles, vehicle-type checkboxes, and vehicle cards with a photo and the hourly price at bottom right. Second `../../refrensi-design/web/dashboard/dashboard-confidency-order-queue.png`: a row of "Quick Stats" cards with big numbers and green and red deltas, status tabs above a table (All, Unfulfilled, Processing, Fulfilled, Refunded, On Hold), a table with coloured status chips, a search field and pagination. Borrowed: the filter panel and cards of the first image for the area and slot list; the Quick Stats row and the status-tabbed table of the second image for transactions (Running, Done, Needs correction, Cancelled); a grouped left sidebar. A style reference, not a copy.

## Architecture

```mermaid
flowchart LR
    A["Camera"] --> B["Edge worker (Python)<br/>detection + OCR"]
    B -- "MQTT: gate events" --> C["Broker"] --> D["Go backend"] --> E[("PostgreSQL")]
    B -. "doubtful plates" .-> F["Attendant correction queue"]
    D --> F
    D --> G["SvelteKit dashboard"]
    D --> H["QRIS adapter"]
    D -- "MQTT: barrier commands" --> I["ESP32"] --> J["Barrier"]
```

## Tech stack

Plate reading must be fast at the gate and keep working if the internet drops, so inference runs on an edge device. The dashboard is used on the manager's computer.

| Layer | Technology | Why |
| --- | --- | --- |
| Edge device | Raspberry Pi 5 with a camera, with or without Hailo | Enough for small models and easy to buy. |
| Edge worker | Python | The vision and OCR libraries live in Python; the worker only reads and decides, the server owns the rules. |
| Plate detection | Retrained YOLOv8n | Fast and light on an edge device. |
| Character reading | PaddleOCR, with a self-built CRNN as a comparison | Two paths give comparison material for the thesis. |
| Barrier | ESP32 with a servo or relay, commands over MQTT | The physical safety runs on its own if the server is down. |
| Messaging | MQTT broker | Light, reliable delivery with last-will messages that reveal a dead device. |
| Backend | Go | A small, stable service for gate events and fees. |
| Database | PostgreSQL, one database per client | Transactions and history. Not multi-tenant. |
| Dashboard | SvelteKit | A live capacity board with little client code. |
| Payment | QRIS through an adapter | Can be switched off by configuration. |

## Data model

Area, Slot, Gate, Camera, Device, Vehicle, Plate, PlateCandidate, Visit, Tariff, Subscription, Payment, Shift, PlateCorrection, BarrierEvent, Alert, AuditLog.

## Key flows

- **Entry:** presence trigger, capture frames, read plate, vote; if confident, record the visit and publish an open command; if doubtful, enqueue for the attendant. A visit is `entered`, `running`, `awaiting payment`, `done`, with `mismatch` (checked by the attendant) and `cancelled` branches.
- **Exit:** capture, read, match to an open visit, compute the fee, take payment (or subscription pass), open the barrier, close the visit.
- **Correction:** the attendant sees the photo and the candidate text, types the right plate with a reason, and the correction is logged; the reading is kept for the accuracy report.
- **Emergency:** the device marks itself offline, a QR ticket is issued, manual openings are noted, and the queue reconciles on return; unmatched items go to the manager.
- **Barrier:** a command is `sent`, `acknowledged` by the ESP32, `opened`, `closed`; no acknowledgement raises an alert.

## Security and reliability

- Authorisation is checked on the server for every request; roles come from the server, not from the dashboard.
- The barrier never opens from a below-threshold reading without an attendant.
- Barrier commands are authenticated per gate, and the physical safety (sensor stops the closing arm) does not depend on the server.
- MQTT topics are scoped per device, with a key per gate that can be revoked.
- Money is stored as integer rupiah; fee computation is a pure function covered by boundary tests.
- Vehicle photos are kept for a limited time and are seen only by authorised roles; plates are personal data and are not sent to any third-party AI service.
- Gate events are idempotent by event id, so a retry after a dropped network never creates a second visit.
- Encrypted daily backup with retention, and a restore that is actually tested.

## Testing

- Plate-reading accuracy per condition (day, night, rain, tilted, dirty) with per-character error tables.
- Unit tests for fee rules at hour and day boundaries, the first-hour rate, daily maximum, grace period, subscriptions and lost tickets.
- A concurrency test with two vehicles at the gate almost at once, and an anti-passback test.
- Failure tests: camera down, network drop mid-visit, barrier stuck, duplicate gate event.
- Slot counts match the entry and exit records after any sequence of events and corrections.
- Permission tests for every role against every sensitive endpoint.

## Development phases

1. Plate detection and reading on still photos with accuracy evaluation.
2. One gate with a barrier, entry and exit records and fees.
3. Correction queue, emergency mode and payment.
4. Live capacity, subscriptions and reports.

## Customization

Fees, the number of areas and slots, the plate confidence threshold, the stay limit, grace and free-exit windows, photo retention, name, logo and colours, through configuration. One client per installation, not multi-tenant.

## Status

The project skeleton is installed and tested: a Go service (`backend/`) with a health endpoint, a SvelteKit dashboard (`dashboard/`) and a Python edge worker (`edge-worker/`) with a plate-confidence decision function, all with passing starter tests and CI. No plate model (YOLO or OCR) is downloaded or trained yet, there is no database schema, MQTT wiring or hardware, and none of the features above is implemented.

## Getting started

### Requirements

- Go 1.27+
- Node.js 24+ and npm
- Python 3.11+ (the starter worker needs no packages)

### 1. Backend (API)

```bash
cd backend
go vet ./...
go test ./...
go run ./cmd/server          # http://localhost:8080  (health check: /healthz)
```

Configuration comes from environment variables; see `.env.example`.

### 2. Dashboard

```bash
cd dashboard
npm install
npm run dev                  # http://localhost:5173
```

### 3. Edge worker

```bash
cd edge-worker
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

### Tests

```bash
cd backend && go vet ./... && go test ./...
cd dashboard && npm run check && npm test && npm run build
cd edge-worker && PYTHONPATH=src python3 -m unittest discover -s tests
```

### Deployment

Containerisation is done by hand on the VPS and is not part of this repository.

## Author

**Rizky Eka Haryadi**  
[GitHub](https://github.com/Rizky28eka) · [LinkedIn](https://www.linkedin.com/in/rizky28eka/) · [Portfolio](https://heyeka.io)
