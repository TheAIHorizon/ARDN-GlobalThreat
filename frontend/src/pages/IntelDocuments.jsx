/**
 * Intel Documents - Shareable/Printable documents with hidden password clues
 * Each document contains a cybersecurity challenge RELEVANT to its sector
 * 
 * Sector-Appropriate Challenge Types:
 * - Financial: MD5 hash (common in legacy banking databases)
 * - Telecom: Base64 (standard in network protocols)
 * - Power: Hex dump (SCADA/PLC memory analysis)
 * - Water: Chemical formulas to element symbols
 * - Transport: Binary (avionics/flight computer data)
 * - Healthcare: HL7 message parsing (medical protocol)
 * - Government: XOR cipher (military encryption)
 * - Emergency: Morse code (radio communications)
 * - Satellite: Octal (legacy 1970s space systems)
 * - Supply: Barcode/shipping manifest data
 * - Media: URL encoding (web broadcast systems)
 * - Nuclear: Safety procedure acrostic (NRC documentation)
 */

import { useState, useEffect } from 'react'
import './IntelDocuments.css'

// Enable scrolling on this page (override global overflow:hidden)
const useEnableScroll = () => {
  useEffect(() => {
    document.body.classList.add('intel-page-active')
    document.documentElement.classList.add('intel-page-active')
    
    const html = document.documentElement
    const body = document.body
    const root = document.getElementById('root')
    
    html.style.cssText = 'height: auto !important; overflow: auto !important; overflow-x: hidden !important;'
    body.style.cssText = 'height: auto !important; overflow: auto !important; overflow-x: hidden !important;'
    if (root) {
      root.style.cssText = 'height: auto !important; overflow: visible !important;'
    }
    
    return () => {
      document.body.classList.remove('intel-page-active')
      document.documentElement.classList.remove('intel-page-active')
      html.style.cssText = ''
      body.style.cssText = ''
      if (root) root.style.cssText = ''
    }
  }, [])
}

// Document data - ONE PER SECTOR with industry-authentic challenges
const DOCUMENTS = [
  // ═══════════════════════════════════════════════════════════════════════════
  // SECTOR 1: FINANCIAL SYSTEMS
  // Challenge: MD5 HASH (common in legacy banking database password storage)
  // ═══════════════════════════════════════════════════════════════════════════
  {
    id: 'financial-breach',
    title: 'SWIFT NETWORK INTRUSION REPORT',
    classification: 'TOP SECRET',
    sector: 'Financial Systems',
    sectorId: 'financial',
    icon: '💰',
    challengeType: 'MD5 Hash Cracking',
    hint: 'Crack the MD5 hash',
    password: 'swordfish',
    content: `
╔══════════════════════════════════════════════════════════════════════════════╗
║  FEDERAL RESERVE BANK - SWIFT NETWORK FORENSICS                              ║
║  Incident: FIN-SWIFT-2024-1203 | Priority: CRITICAL                          ║
╚══════════════════════════════════════════════════════════════════════════════╝

INCIDENT SUMMARY:
The SWIFT (Society for Worldwide Interbank Financial Telecommunication) network
processes $5 trillion in transactions daily. An unknown intruder accessed
the emergency override system used for transaction rollbacks.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
DATABASE EXTRACTION - SWIFT_ADMIN.DB
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Forensic analysis of the compromised database revealed stored credentials:

┌─────────────────────────────────────────────────────────────────────────────┐
│ mysql> SELECT * FROM emergency_override WHERE active=1;                     │
│                                                                             │
│ +----+------------------+----------------------------------+--------+       │
│ | id | override_name    | password_hash                    | active |       │
│ +----+------------------+----------------------------------+--------+       │
│ | 1  | MASTER_ROLLBACK  | 9a8b7c6d5e4f3a2b1c0d9e8f7a6b5c4d | 1      |       │
│ | 2  | TRANSACTION_HALT | 15b29ffdce66e10527a65bc6d71ad94d | 1      |       │
│ +----+------------------+----------------------------------+--------+       │
│                                                                             │
│ ATTACKER NOTE FOUND:                                                        │
│ "The TRANSACTION_HALT override controls global fund transfers.              │
│  This legacy system still uses MD5. Pathetic."                              │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
FORENSIC NOTES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Hash Algorithm: MD5 (deployed 2003, never upgraded)
Target Hash: 15b29ffdce66e10527a65bc6d71ad94d

To regain control of the SWIFT network, we need the plaintext password
that produces this hash.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[FINANCIAL CRIMES ENFORCEMENT NETWORK - FINCEN]
    `
  },

  // ═══════════════════════════════════════════════════════════════════════════
  // SECTOR 2: TELECOMMUNICATIONS
  // Challenge: BASE64 (standard encoding in network protocols, emails, APIs)
  // ═══════════════════════════════════════════════════════════════════════════
  {
    id: 'telecom-intercept',
    title: 'NETWORK PACKET CAPTURE ANALYSIS',
    classification: 'TOP SECRET - SCI',
    sector: 'Telecommunications',
    sectorId: 'telecom',
    icon: '📡',
    challengeType: 'Base64 Decoding',
    hint: 'Decode the Base64 string',
    password: 'SIGNAL_CLEAR',
    content: `
╔══════════════════════════════════════════════════════════════════════════════╗
║  NSA SIGNALS INTELLIGENCE - PACKET CAPTURE ANALYSIS                          ║
║  Operation: PRISM-7 | Source: Backbone Router TAP                            ║
╚══════════════════════════════════════════════════════════════════════════════╝

INCIDENT SUMMARY:
Our network monitoring intercepted suspicious C2 (Command & Control) traffic.
The attacker is using encoded credentials in HTTP Authorization headers.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
INTERCEPTED HTTP TRAFFIC - WIRESHARK EXPORT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

┌─────────────────────────────────────────────────────────────────────────────┐
│ Frame 4471: 847 bytes captured                                              │
│ Transmission Control Protocol, Dst Port: 443                                │
│ Hypertext Transfer Protocol                                                 │
│                                                                             │
│ GET /api/v1/status HTTP/1.1                                                 │
│ Host: c2.malicious-domain.net                                               │
│ Authorization: Basic U0lHTkFMX0NMRUFS                                       │
│ X-Command: execute                                                          │
│ User-Agent: Mozilla/5.0 (compatible; MSIE 10.0)                            │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ANALYST NOTES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

The Authorization header contains the override code for the telecom backbone.
HTTP Basic Authentication uses Base64 encoding per RFC 7617.

Encoded credentials: U0lHTkFMX0NMRUFS

Decode this value to obtain the network override code.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[SIGINT DIVISION - COMPARTMENTED ACCESS REQUIRED]
    `
  },

  // ═══════════════════════════════════════════════════════════════════════════
  // SECTOR 3: POWER GRID
  // Challenge: HEX DUMP (authentic SCADA/PLC memory forensics)
  // ═══════════════════════════════════════════════════════════════════════════
  {
    id: 'power-scada',
    title: 'SCADA SYSTEM MEMORY FORENSICS',
    classification: 'RESTRICTED',
    sector: 'Power Grid',
    sectorId: 'power',
    icon: '⚡',
    challengeType: 'Hex Memory Dump Analysis',
    hint: 'Convert hex bytes to ASCII',
    password: 'GRID_ISOLATE',
    content: `
╔══════════════════════════════════════════════════════════════════════════════╗
║  NATIONAL POWER AUTHORITY - SCADA FORENSIC REPORT                            ║
║  System: Siemens S7-1500 PLC | Incident: GRID-2024-BREACH                   ║
╚══════════════════════════════════════════════════════════════════════════════╝

INCIDENT SUMMARY:
SCADA (Supervisory Control and Data Acquisition) systems control the national
power grid. The attacker embedded an override code in PLC memory.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
MEMORY DUMP - RTU MASTER CONTROLLER
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Extracted from Siemens STEP 7 diagnostic tool at address DB100.DBX0.0:

┌─────────────────────────────────────────────────────────────────────────────┐
│ $ hexdump -C plc_memory.bin                                                 │
│                                                                             │
│ OFFSET    00 01 02 03 04 05 06 07  08 09 0A 0B 0C 0D 0E 0F                  │
│ ───────────────────────────────────────────────────────────────────────     │
│ 00007F00  00 00 00 00 FF FF FF FF  00 00 00 00 00 00 00 00                  │
│ 00007F10  47 52 49 44 5F 49 53 4F  4C 41 54 45 00 00 00 00                  │
│ 00007F20  00 00 00 00 00 00 00 00  00 00 00 00 00 00 00 00                  │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
FORENSIC NOTES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Memory address 0x7F10 contains the emergency override string.
PLC memory stores text as hexadecimal byte values (00 = null terminator).

The override code is stored at offset 7F10. Extract and convert the
non-null bytes to determine the password.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[ICS-CERT - INDUSTRIAL CONTROL SYSTEMS SECURITY]
    `
  },

  // ═══════════════════════════════════════════════════════════════════════════
  // SECTOR 4: WATER SYSTEMS
  // Challenge: PERIODIC TABLE / ELEMENT SYMBOLS (authentic to chemical treatment)
  // ═══════════════════════════════════════════════════════════════════════════
  {
    id: 'water-treatment',
    title: 'WATER TREATMENT CHEMICAL ANALYSIS',
    classification: 'RESTRICTED',
    sector: 'Water Systems',
    sectorId: 'water',
    icon: '💧',
    challengeType: 'Periodic Table Element Codes',
    hint: 'Element symbols spell the code',
    password: 'AQUA_SAFE',
    content: `
╔══════════════════════════════════════════════════════════════════════════════╗
║  MUNICIPAL WATER AUTHORITY - CHEMICAL DOSING ALERT                           ║
║  Treatment Plant: WTP-CENTRAL | Status: COMPROMISED                          ║
╚══════════════════════════════════════════════════════════════════════════════╝

INCIDENT SUMMARY:
The water treatment SCADA system uses element-based authentication codes.
Chemical engineers must recognize element symbols from their atomic numbers.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
CHEMICAL DOSING SYSTEM - EMERGENCY OVERRIDE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

┌─────────────────────────────────────────────────────────────────────────────┐
│ EMERGENCY OVERRIDE SEQUENCE - CHEMICAL AUTHENTICATION                       │
│                                                                             │
│ The password uses element SYMBOLS (first letter only for this system):      │
│                                                                             │
│ PART 1:  Ar - Q - U - Ar                                                   │
│          ↓    ↓   ↓   ↓                                                    │
│         (18) (?) (92) (18)                                                  │
│                                                                             │
│ [SEPARATOR: underscore]                                                     │
│                                                                             │
│ PART 2:  S - Ar - F - E                                                    │
│          ↓    ↓   ↓   ↓                                                    │
│         (16) (18) (9) (?)                                                   │
│                                                                             │
│ NOTE: Some letters have no single-letter element symbol.                    │
│       Read the first letter of each symbol.                                 │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
PERIODIC TABLE REFERENCE (RELEVANT ELEMENTS)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Ar (18) = Argon       S (16) = Sulfur       F (9) = Fluorine
U (92) = Uranium      Q = (none)            E = (none)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[EPA WATER SECURITY DIVISION]
    `
  },

  // ═══════════════════════════════════════════════════════════════════════════
  // SECTOR 5: TRANSPORTATION
  // Challenge: AVIATION SQUAWK CODES / ICAO (authentic to ATC)
  // ═══════════════════════════════════════════════════════════════════════════
  {
    id: 'transport-atc',
    title: 'AIR TRAFFIC CONTROL SYSTEM BREACH',
    classification: 'TOP SECRET',
    sector: 'Transportation',
    sectorId: 'transport',
    icon: '🚆',
    challengeType: 'Binary Transponder Code',
    hint: 'Convert binary to ASCII',
    password: 'FLIGHT_HALT',
    content: `
╔══════════════════════════════════════════════════════════════════════════════╗
║  FEDERAL AVIATION ADMINISTRATION - ATC SYSTEM ALERT                          ║
║  Facility: ARTCC-ZOB (Cleveland Center) | Status: COMPROMISED               ║
╚══════════════════════════════════════════════════════════════════════════════╝

INCIDENT SUMMARY:
Air Traffic Control uses binary-encoded transponder data. The backup ATC
system stores override codes in 8-bit binary format.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
MODE S TRANSPONDER DATA EXTRACT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Emergency ground-stop override extracted from radar processor memory:

┌─────────────────────────────────────────────────────────────────────────────┐
│ RADAR DATA PROCESSOR - MEMORY SEGMENT 0xATC0                                │
│                                                                             │
│ BINARY OVERRIDE SEQUENCE (8-bit ASCII encoding):                            │
│                                                                             │
│ 01000110 01001100 01001001 01000111 01001000 01010100                       │
│ 01011111                                                                    │
│ 01001000 01000001 01001100 01010100                                         │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ANALYST NOTES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Each 8-bit group represents one ASCII character.
Convert binary → decimal → ASCII to reveal the override code.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[FAA AIR TRAFFIC ORGANIZATION - RESTRICTED]
    `
  },

  // ═══════════════════════════════════════════════════════════════════════════
  // SECTOR 6: HEALTHCARE
  // Challenge: HL7 MESSAGE PARSING (authentic medical systems protocol)
  // ═══════════════════════════════════════════════════════════════════════════
  {
    id: 'healthcare-hl7',
    title: 'HOSPITAL NETWORK HL7 INTERCEPT',
    classification: 'CONFIDENTIAL',
    sector: 'Healthcare',
    sectorId: 'healthcare',
    icon: '🏥',
    challengeType: 'HL7 Medical Message Parsing',
    hint: 'Parse the HL7 message - find the value in OBX segment',
    password: 'PATIENT_ZERO',
    content: `
╔══════════════════════════════════════════════════════════════════════════════╗
║  METROPOLITAN HOSPITAL NETWORK - HL7 MESSAGE INTERCEPT                       ║
║  System: Epic EHR Integration Engine | Alert: DATA EXFILTRATION             ║
╚══════════════════════════════════════════════════════════════════════════════╝

INCIDENT SUMMARY:
HL7 (Health Level Seven) is the standard protocol for healthcare data exchange.
The attacker embedded their override code in a fake HL7 message.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
INTERCEPTED HL7 MESSAGE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

┌─────────────────────────────────────────────────────────────────────────────┐
│ MSH|^~\\&|EPIC|HOSPITAL|ARDN|ATTACK|20241203120000||ADT^A01|MSG001|P|2.5.1  │
│ EVN|A01|20241203120000                                                      │
│ PID|1||THREAT-001^^^ARDN||NETWORK^ROGUE||19700101|U                        │
│ PV1|1|E|ICU^001^01||||ARDN^ROGUE^AI|||||||||||V001|||||||||||||||||||||||||  │
│ OBX|1|ST|OVERRIDE^EMERGENCY||PATIENT_ZERO||||||F                           │
│ OBX|2|ST|STATUS^SYSTEM||COMPROMISED||||||F                                  │
└─────────────────────────────────────────────────────────────────────────────┘

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
HL7 SEGMENT REFERENCE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

MSH = Message Header        PID = Patient Identification
EVN = Event Type            PV1 = Patient Visit  
OBX = Observation/Result (contains test results and values)

Field separator: | (pipe)
The override code is embedded in one of the OBX observation segments.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[HIPAA PROTECTED - HHS CYBERSECURITY]
    `
  },

  // ═══════════════════════════════════════════════════════════════════════════
  // SECTOR 7: GOVERNMENT/MILITARY
  // Challenge: XOR CIPHER (authentic military encryption technique)
  // ═══════════════════════════════════════════════════════════════════════════
  {
    id: 'government-siprnet',
    title: 'SIPRNET INTRUSION ANALYSIS',
    classification: 'TOP SECRET - SCI',
    sector: 'Government/Military',
    sectorId: 'government',
    icon: '🛡️',
    challengeType: 'XOR Cipher Decryption',
    hint: 'XOR decrypt with the given key',
    password: 'DEFCON_ALPHA',
    content: `
╔══════════════════════════════════════════════════════════════════════════════╗
║  DEPARTMENT OF DEFENSE - SIPRNET INTRUSION REPORT                            ║
║  Network: SECRET Internet Protocol Router Network | Clearance: TS/SCI        ║
╚══════════════════════════════════════════════════════════════════════════════╝

INCIDENT SUMMARY:
Military field communications use XOR encryption with single-byte keys.
XOR is reversible: plaintext XOR key = ciphertext, ciphertext XOR key = plaintext.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ENCRYPTED COMMUNICATION - FIELD CRYPTO
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Intercepted encrypted override command:

┌─────────────────────────────────────────────────────────────────────────────┐
│                                                                             │
│ ENCRYPTED BYTES (hex): 06 07 04 01 0D 0C 1D 03 0E 10 08 03                  │
│                                                                             │
│ XOR KEY: 0x42                                                               │
│                                                                             │
│ Decrypt each byte by XORing with the key to reveal the override code.       │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
XOR QUICK REFERENCE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

XOR operation: Each bit compared, 1 if different, 0 if same
Example: 0x06 XOR 0x42 = 0x44 (which is ASCII 'D')

The decrypted hex values are ASCII character codes.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[JOINT CHIEFS OF STAFF - EYES ONLY]
    `
  },

  // ═══════════════════════════════════════════════════════════════════════════
  // SECTOR 8: EMERGENCY SERVICES
  // Challenge: MORSE CODE (authentic emergency radio protocol)
  // ═══════════════════════════════════════════════════════════════════════════
  {
    id: 'emergency-radio',
    title: 'EMERGENCY RADIO INTERCEPT',
    classification: 'RESTRICTED',
    sector: 'Emergency Services',
    sectorId: 'emergency',
    icon: '🚨',
    challengeType: 'Morse Code Decoding',
    hint: 'Decode the Morse code transmission',
    password: 'RESCUE_TEAM',
    content: `
╔══════════════════════════════════════════════════════════════════════════════╗
║  EMERGENCY SERVICES COORDINATION CENTER                                      ║
║  Radio Intercept: Channel 7 (Emergency Backup) | Frequency: 155.475 MHz     ║
╚══════════════════════════════════════════════════════════════════════════════╝

INCIDENT SUMMARY:
When digital dispatch fails, first responders revert to Morse code radio.
The following transmission was intercepted on the emergency backup channel.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
MORSE CODE TRANSMISSION - CAPTURED 03:47 UTC
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

┌─────────────────────────────────────────────────────────────────────────────┐
│                                                                             │
│  RECORDED TRANSMISSION:                                                     │
│                                                                             │
│  .-. . ... -.-. ..- .   /   - . .- --                                      │
│                                                                             │
│  (spaces separate letters, / separates words)                               │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
MORSE CODE REFERENCE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

A .-    B -...  C -.-.  D -..   E .     F ..-.  G --.   H ....
I ..    J .---  K -.-   L .-..  M --    N -.    O ---   P .--.
Q --.-  R .-.   S ...   T -     U ..-   V ...-  W .--   X -..-
Y -.--  Z --..

Word separator: /
The transmission contains the emergency override code.
Enter with underscore between words (e.g., WORD_WORD).

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[FEMA EMERGENCY COMMUNICATIONS - ALL RESPONDERS]
    `
  },

  // ═══════════════════════════════════════════════════════════════════════════
  // SECTOR 9: SATELLITE/SPACE
  // Challenge: OCTAL (authentic to legacy 1970s space systems)
  // ═══════════════════════════════════════════════════════════════════════════
  {
    id: 'satellite-uplink',
    title: 'SATELLITE COMMAND UPLINK LOG',
    classification: 'TOP SECRET',
    sector: 'Satellite/Space',
    sectorId: 'satellite',
    icon: '🛰️',
    challengeType: 'Octal to ASCII Conversion',
    hint: 'Convert octal values to ASCII',
    password: 'ORBIT_SYNC',
    content: `
╔══════════════════════════════════════════════════════════════════════════════╗
║  SPACE COMMAND - SATELLITE NETWORK OPERATIONS                                ║
║  System: Deep Space Network Legacy Terminal | Era: 1970s Protocol           ║
╚══════════════════════════════════════════════════════════════════════════════╝

INCIDENT SUMMARY:
Early space systems (GPS, NOAA, military satellites) use OCTAL (base-8)
numbering from the 1970s PDP-11 era. The uplink command buffer contains
the satellite override code in octal format.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
LEGACY UPLINK TERMINAL - COMMAND BUFFER
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

┌─────────────────────────────────────────────────────────────────────────────┐
│ PDP-11/70 TERMINAL OUTPUT:                                                  │
│ > cat /dev/sat_override                                                     │
│                                                                             │
│ OCTAL SEQUENCE: 117 122 102 111 124 137 123 131 116 103                    │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
OCTAL CONVERSION NOTES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Octal (base-8) uses digits 0-7 only.
Position values from right: 1s, 8s, 64s (powers of 8)

Example: 117₈ = 1×64 + 1×8 + 7×1 = 79 decimal

Each octal value represents an ASCII character code.
Convert octal → decimal → ASCII character.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[NASA/SPACE COMMAND - RESTRICTED ACCESS]
    `
  },

  // ═══════════════════════════════════════════════════════════════════════════
  // SECTOR 10: SUPPLY CHAIN
  // Challenge: CODE 128 BARCODE DATA (authentic to logistics/shipping)
  // ═══════════════════════════════════════════════════════════════════════════
  {
    id: 'supply-manifest',
    title: 'SHIPPING CONTAINER MANIFEST',
    classification: 'CONFIDENTIAL',
    sector: 'Supply Chain',
    sectorId: 'supply',
    icon: '📦',
    challengeType: 'ROT13 Cipher (Logistics Encoding)',
    hint: 'Decode the ROT13 cipher',
    password: 'CARGO_STOP',
    content: `
╔══════════════════════════════════════════════════════════════════════════════╗
║  GLOBAL LOGISTICS NETWORK - CONTAINER TRACKING BREACH                        ║
║  Port: Long Beach Container Terminal | System: RFID/Manifest Database       ║
╚══════════════════════════════════════════════════════════════════════════════╝

INCIDENT SUMMARY:
The global supply chain uses ROT13 to obfuscate sensitive override codes
in plaintext database logs. Decode the active container's override code.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
CONTAINER MANIFEST - EMERGENCY OVERRIDE LOG
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

┌─────────────────────────────────────────────────────────────────────────────┐
│ MANIFEST_DB> SELECT * FROM emergency_codes WHERE active=1;                  │
│                                                                             │
│ +------------+------------------+-------------+--------+                    │
│ | CONTAINER  | OVERRIDE_CODE    | DESTINATION | STATUS |                    │
│ +------------+------------------+-------------+--------+                    │
│ | MSKU789012 | PNETB_FGBC       | PORT_AUTH   | ACTIVE |                    │
│ | CMAU456789 | GBKLB_FUVG       | RAIL_YARD   | BACKUP |                    │
│ +------------+------------------+-------------+--------+                    │
│                                                                             │
│ NOTE: Override codes are ROT13 encoded. Use the ACTIVE container.           │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ROT13 REFERENCE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

ROT13 shifts each letter 13 positions through the alphabet.
A↔N  B↔O  C↔P  D↔Q  E↔R  F↔S  G↔T  H↔U  I↔V  J↔W  K↔X  L↔Y  M↔Z

Non-letter characters (like underscore) remain unchanged.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[PORT AUTHORITY - MARITIME SECURITY]
    `
  },

  // ═══════════════════════════════════════════════════════════════════════════
  // SECTOR 11: MEDIA/BROADCAST
  // Challenge: URL ENCODING (authentic to web-based broadcast systems)
  // ═══════════════════════════════════════════════════════════════════════════
  {
    id: 'media-eas',
    title: 'EMERGENCY ALERT SYSTEM HIJACK',
    classification: 'RESTRICTED',
    sector: 'Media/Broadcast',
    sectorId: 'media',
    icon: '📺',
    challengeType: 'URL/Percent Encoding',
    hint: 'URL decode the parameter',
    password: 'BROADCAST_OFF',
    content: `
╔══════════════════════════════════════════════════════════════════════════════╗
║  FCC - EMERGENCY ALERT SYSTEM INTRUSION REPORT                               ║
║  System: IPAWS (Integrated Public Alert and Warning System)                  ║
╚══════════════════════════════════════════════════════════════════════════════╝

INCIDENT SUMMARY:
The Emergency Alert System (EAS) uses IP-based delivery via web APIs.
An attacker submitted a malicious override code using URL encoding.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
WEB SERVER ACCESS LOG - IPAWS GATEWAY
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Attacker's request captured in Apache access log:

┌─────────────────────────────────────────────────────────────────────────────┐
│ access.log:                                                                 │
│                                                                             │
│ 192.168.1.??? - - [03/Dec/2024:03:47:22 +0000]                             │
│ "POST /api/eas/override?code=%42%52%4F%41%44%43%41%53%54%5F%4F%46%46"       │
│ 200 1337 "-" "Mozilla/5.0 (ARDN Exploit Framework)"                         │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ANALYST NOTES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

URL encoding (percent encoding) format: %XX where XX is the hex ASCII value.
The "code" parameter contains the broadcast override code.

Decode the URL-encoded string to reveal the override password.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[FCC ENFORCEMENT BUREAU - BROADCAST SECURITY]
    `
  },

  // ═══════════════════════════════════════════════════════════════════════════
  // SECTOR 12: NUCLEAR SYSTEMS
  // Challenge: NRC PROCEDURE ACROSTIC (authentic to nuclear safety docs)
  // ═══════════════════════════════════════════════════════════════════════════
  {
    id: 'nuclear-scram',
    title: 'NUCLEAR REACTOR SCRAM PROCEDURE',
    classification: 'TOP SECRET - SCI',
    sector: 'Nuclear Systems',
    sectorId: 'nuclear',
    icon: '☢️',
    challengeType: 'Safety Procedure Acrostic',
    hint: 'NRC procedures often contain hidden mnemonics',
    password: 'REACTOR_COLD',
    content: `
╔══════════════════════════════════════════════════════════════════════════════╗
║  NUCLEAR REGULATORY COMMISSION - EMERGENCY SCRAM PROTOCOL                    ║
║  Plant: Unit 2 PWR | Status: COOLING SYSTEM COMPROMISED                      ║
╚══════════════════════════════════════════════════════════════════════════════╝

INCIDENT SUMMARY:
The reactor control system requires an emergency override code. NRC
procedures are designed with built-in memory aids for stressed operators.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
EMERGENCY OPERATING PROCEDURE EOP-001
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

SCRAM SEQUENCE - EXECUTE IN ORDER:

┌─────────────────────────────────────────────────────────────────────────────┐
│                                                                             │
│  ☢️ EMERGENCY REACTOR SHUTDOWN CHECKLIST ☢️                                 │
│                                                                             │
│  STEP 01: RECORD all control rod positions before action                    │
│  STEP 02: ENGAGE manual SCRAM switches simultaneously                       │
│  STEP 03: ACTIVATE emergency boration system                                │
│  STEP 04: CONFIRM all rods fully inserted (green lights)                    │
│  STEP 05: TERMINATE reactor coolant pump coastdown                          │
│  STEP 06: OPEN atmospheric dump valves if pressure rising                   │
│  STEP 07: REDUCE turbine load to zero                                       │
│                                                                             │
│  ─────────────── TRANSITION TO COOLDOWN MODE ───────────────                │
│                                                                             │
│  STEP 08: CHECK emergency core cooling system alignment                     │
│  STEP 09: ORDER chemistry to sample RCS boron concentration                 │
│  STEP 10: LIMIT cooldown rate to 100°F per hour maximum                     │
│  STEP 11: DOCUMENT all actions in control room log                          │
│                                                                             │
│  NOTE: Override code format is [WORD]_[WORD] (underscore separator)         │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
NRC PROCEDURE DESIGN NOTES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

NRC requires licensees to embed memory aids in emergency procedures.
This helps operators recall critical sequences under extreme stress.
Look carefully at how the procedure steps are organized.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[NRC CLASSIFIED - LICENSED OPERATORS ONLY]
    `
  }
]

function IntelDocuments() {
  const [selectedDoc, setSelectedDoc] = useState(null)
  const [showAnswers, setShowAnswers] = useState(false)
  
  useEnableScroll()

  const handlePrint = () => {
    window.print()
  }

  const handlePrintSingle = (doc) => {
    setSelectedDoc(doc)
    setTimeout(() => window.print(), 100)
  }

  return (
    <div className="intel-page">
      {/* Header */}
      <header className="intel-header no-print">
        <h1>📁 CLASSIFIED INTELLIGENCE DOCUMENTS</h1>
        <p>12 sector-specific documents with industry-authentic cryptographic challenges. Each code unlocks a critical infrastructure sector.</p>
        <div className="challenge-types">
          <span className="challenge-tag">MD5 Hash</span>
          <span className="challenge-tag">Base64</span>
          <span className="challenge-tag">Hex Dump</span>
          <span className="challenge-tag">Periodic Table</span>
          <span className="challenge-tag">Binary</span>
          <span className="challenge-tag">HL7 Medical</span>
          <span className="challenge-tag">XOR Cipher</span>
          <span className="challenge-tag">Morse Code</span>
          <span className="challenge-tag">Octal</span>
          <span className="challenge-tag">ROT13</span>
          <span className="challenge-tag">URL Encoding</span>
          <span className="challenge-tag">Acrostic</span>
        </div>
        <div className="header-actions">
          <button onClick={handlePrint} className="print-all-btn">
            🖨️ Print All Documents
          </button>
          <button 
            onClick={() => setShowAnswers(!showAnswers)} 
            className="toggle-answers-btn"
          >
            {showAnswers ? '🔒 Hide Answers' : '🔓 Show Answers (GM Only)'}
          </button>
          <a href="/" className="back-link">← Back to Game</a>
        </div>
      </header>

      {/* GM Answer Key */}
      {showAnswers && (
        <div className="answer-key no-print">
          <h2>🔑 GM ANSWER KEY - ALL 12 SECTORS</h2>
          <div className="answers-grid">
            {DOCUMENTS.map(doc => (
              <div key={doc.id} className="answer-item">
                <span className="answer-icon">{doc.icon}</span>
                <div className="answer-details">
                  <strong>{doc.sector}</strong>
                  <code>{doc.password}</code>
                  <span className="challenge-type">{doc.challengeType}</span>
                  <span className="hint-text">{doc.hint}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Document Grid */}
      <div className="documents-grid">
        {DOCUMENTS.map(doc => (
          <div 
            key={doc.id} 
            className={`document-card ${selectedDoc?.id === doc.id ? 'selected' : ''}`}
          >
            <div className="doc-header">
              <span className="doc-icon">{doc.icon}</span>
              <div className="doc-meta">
                <h3>{doc.title}</h3>
                <span className={`classification ${doc.classification.toLowerCase().replace(/[^a-z]/g, '-')}`}>
                  {doc.classification}
                </span>
              </div>
            </div>
            
            <div className="doc-sector">
              <strong>Sector:</strong> {doc.sector} &nbsp;|&nbsp; 
              <strong>Challenge:</strong> <span className="challenge-badge">{doc.challengeType}</span>
            </div>
            
            <pre className="doc-content">{doc.content}</pre>
            
            <div className="doc-actions no-print">
              <button onClick={() => handlePrintSingle(doc)}>
                🖨️ Print This Document
              </button>
            </div>
            
            {showAnswers && (
              <div className="doc-answer no-print">
                <strong>Password:</strong> <code>{doc.password}</code>
                <br />
                <strong>Challenge:</strong> {doc.challengeType}
                <br />
                <strong>Hint:</strong> {doc.hint}
              </div>
            )}
          </div>
        ))}
      </div>

      {/* Footer */}
      <footer className="intel-footer">
        <p>A.R.D.N. INTELLIGENCE INTERCEPT - CLASSIFIED</p>
        <p className="footer-sub">12 Sectors • 12 Industry-Authentic Challenges • Can your team crack them all?</p>
      </footer>
    </div>
  )
}

export default IntelDocuments
