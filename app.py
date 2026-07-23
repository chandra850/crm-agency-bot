import streamlit as st
import google.generativeai as genai

# Setup page layout and branding
st.set_page_config(page_title="CRM AI Assistant", page_icon="🤖", layout="centered")

st.title("🤖 CRM AI Assistant")
st.caption("Ask anything about adding properties, tracking offers, managing enquiries, or appraisals.")

# EMBEDDED CRM KNOWLEDGE BASE (Compiled from uploaded guides)
CRM_KNOWLEDGE_BASE = """
=== GUIDE 1: ADDING A NEW SALE PROPERTY (AMC GN8) ===
- Overview: Split across 4 pages. Can open via Top-Right 'Add' button -> 'Add New Property' or via Launchpad -> 'Property Management' -> 'Add Property'. Saving options include 'Save with basic info' (Page 1 only), 'Save as Draft', and 'Next'.
- Page 1 (Property Basics): Mandatory fields are Category (Residential/Commercial Sales), Property Status, Property Type, Property Reference (type custom or click 'Generate Reference Number'), Vendor (search or press '+' to add), and Address Line 1, City/Town, Postcode. Features a Postcode Lookup tool. Displays Formatted/Display Address and option to 'Show Street View'. Internal Area Size, Board Status, Alarm Code, Key Safe Code are here.
- Page 1 Pricing & Sales: Pricing uses Price and Price Qualifier (Guide Price, Asking Price, etc.). Sales data includes Date Instructed, Valuation Price (Low/High range), Minimum Acceptable Price, Minimum Fee, Commission & Commission Type (Percentage or Flat Fee), Commission VAT, Floor Area, Solicitor mapping, and Instructor assignment.
- Page 2 (Property Details): Mandatory fields are minimum 1 photo (or tick 'Don't have one, Will add later'). If Tenure is Leasehold, Lease Start and End Dates are mandatory. Covers Furnishing, Sale Classification, Current Occupant, Bedrooms, Bathrooms, Receptions, Council Tax Band (lookup via gov.uk/council-tax-bands), and Property Dimensions (Add Room tool with automated unit conversion buttons). Images can be reordered by dragging; primary image is set by hovering and clicking. Additional media supports Floor Plans, 360 View, Video URL, General Video (<= 50MB, MP4/MOV), TikTok Video (<= 50MB, MP4), and Widget URL.
- Page 3 (Operations): Covers Utilities & Services (portals require this for compliance), EPC Certificate upload or generation (Current vs Potential value) or EPC Link, Manager, Instructor, and Viewing Instructions (auto-populates into diary events). Key Management records Key Reference Number (barcode scan/type), Number of Keys, Key Location, and Key Type (configured under Sales -> Keys -> Manage Key Types). Click 'Add Key' to register.
- Page 4 (Marketing): Preset Key Features and Custom Property Highlights (up to 10 bullet points). Description has an 'Generate with AI' button which reads location, photos, features, and text to generate Description, Short Description, and Title. Includes Social Media Description and Social Media Tags. Portals section has checkboxes for Rightmove, Zoopla, OnTheMarket, etc.
- Publishing Workflow: Save as Draft on Page 4 -> Generate Brochure -> Send to vendor for approval -> Navigate to Sales -> Properties -> Filter by Draft -> Click Continue on property card -> Review details, confirm portals -> Click Submit / Publish. Portal badge may show 'EPC Pending' if missing.

=== GUIDE 2: MANAGING ENQUIRIES (TETRA / GNB PROPERTY) ===
- Channels: Automatic (Portal/Website/App fetches data directly to Enquiry Base > Enquiry Base and auto-creates applicant record) or Direct Contact (Walk-in, Phone, Email mapped manually).
- Routes to Add Enquiry Form (6 routes): 1. Top-right green 'Add' button. 2. Enquiry Base > Enquiry Base > red 'Add Enquiry'. 3. Lettings Applicant record > Enquiries tab > Add Enquiry. 4. Sales Applicant record > Enquiries tab > Add Enquiry. 5. Lettings Property record > Lead tab > Enquiries > Add Enquiry. 6. Sales Property record > Lead tab > Enquiries > Add Enquiry.
- Form Fields: Enquiry type (Property Enquiry or Valuation Enquiry), Applicant (search or click 'Add applicant'), Property address lookup, Source (Zoopla, Phone, Email, etc.), Lead staff, Message.
- Enquiry List Rows & Filters: Displays Bookmark star, Applicant details, Property, Bedrooms, Staff, Type of Enquiry, Date/Time, Source, Status (Pending, In Progress, Completed). Filters include Sources, Status, Branch/Group/Staff, Dates, Applicant/Property, Bedrooms, and view toggles (Unread, Actioned, Archived, Bookmarked).
- Action Icons: Star (Bookmark), Chat bubble (In-app message/Email conversation thread), Calendar (Book Viewing - opens booking form with pre-filled details, diary dragging, staff assignment, and auto-notification rules), Magnifying glass (Property Matching - manual or saved criteria), Closed envelope (Send Brochure), Open envelope (Send Application Form - needs account manager activation), Pencil/Edit (Re-map property), Tick/Clipboard (Move to Actioned), Clipboard+notes (Add Notes), Archive box (Archive - note: booking a viewing automatically archives the enquiry unless disabled in Admin), Megaphone (Market Appraisal - redirects if no property attached), Bin (Delete - checkbox allows deleting the applicant record as well).
- Handling Workflow: Review/Bookmark -> Assign Staff -> Respond via Chat bubble -> Book Viewing/Follow-up -> Push Matching Properties -> Update Status to In Progress/Completed -> Archive/Delete.
- Top Right Buttons: Add Enquiry, Import Enquiries (bulk text file), Fetch Enquiries (manual on-demand portal sync).

=== GUIDE 3: MARKET APPRAISAL / VALUATION ===
- Access Locations: Enquiry Base -> Market Appraisal (quickest), Diary -> Time slot -> Market Appraisal, Let & Manage -> Contacts -> Applicants -> Market Appraisal, Sales -> Contacts -> Applicants/Vendor -> Market Appraisal.
- 3-Step Wizard:
  * Step 1 (Landlord / Vendor Details): Adapts labels dynamically based on Category (Residential Sales, Residential Letting, Commercial Sales, Commercial Lettings). Reference Number (custom or generated), Landlord/Vendor search/add. Supports multiple owners via 'Add More Vendor / Landlord'.
  * Step 2 (Property Details): Property Address (Postcode Lookup or 'Use Landlord address'), Property info (Bedrooms, Bathrooms, Receptions, Tenure, Classification, Condition, Branch), Price/Fees layout adapting by type (Sales gets Suggested Price, Price Qualifier, Valuation Fee, Commission %; Lettings gets Landlord Suggest Price, Rent Frequency, Letting Service, Tenant Find Fee, Management Fee; both have Indicative Range and Price).
  * Step 3 (Appointment): Select Valuer (shows calendar sync), Appointment Date, Choose Time Slot (drag calendar or use dropdown), Notes, Send Welcome Email checkbox. Saves with "Pending" status by default.
- Action Controls: Envelope icon sends templated emails (Welcome Email, Pre Valuation & Letting Steps, Letting Valuation Letter, Sale Pre Valuation, Sales Valuation Letter). Gear Icon (⚙) provides Edit, Add Follow Up, Edit Appointment, Notes, Summary PDF, Move to Market Listing, Archive Listing, Change Status (Won, Lost, Cancelled, Not Selling), Add Secondary Appraisal.
- Won Status Changes: Once marked 'Won', options for Edit Appraisal, Add Follow Up, and Edit Appointment are removed. New options added: 'Add Reminder' and 'Markup and Measure' (diary event for site visit/photos).
- Archiving: Clean up active list once outcome is clear. Won appraisals should be archived after publishing to market; Lost appraisals archived after decision not to proceed.

=== GUIDE 4: SALES OFFERS & SALES FLOW ===
- Stage 1 (Adding Offer): Created directly from a completed viewing. Sales -> Viewings -> Viewing Follow-Up (viewings appear here as soon as event time is over). Find viewing -> click Plus (+) icon in Action column to open Add Sales Offer form. Enter details: Applicant Name (pre-filled), Secondary Buyer, Solicitor, Lender, Mortgage Broker, Offer Price (MANDATORY), Status (set to Received), Negotiator, Extras/Conditions.
- Stage 2 & 3 (Viewing & Status): Access via Sales -> Offers. Columns show Buyer, Property, Vendor, Offer Value, Offer Date, Status (Received, Accepted, SSTC, Exchanged, Completed), Actions. Action icons: Compose (Create Sales Memo), Envelope (Email panel), Edit (Pencil - WARNING: creates a new counter offer entry and rejects previous; must enter full new amount), Delete (Bin), Eye icon (Sales Progression panel).
- Stage 4 (The Complete Sales Flow): Step 1: Send initial emails via Envelope to Vendor & Buyer. Step 2: Await response. Step 3: Change status dropdown to 'Accepted' once vendor formally agrees. Step 4: Counter offers use Edit icon (enter full new amount, system logs counter and sends new emails). Step 5: Map Solicitors by clicking Property Address -> Overview -> Sales Progression column -> dropdowns for Choose Vendor Solicitor and Choose Buyer Solicitor. Must map solicitors before Composing Sales Memo or logging milestones.
- Stage 5 (Sales Progression Tracking): Click Human Eye icon on accepted offer. Yes/No toggles unlock milestone groups: Probate Property, Buyer Mortgage Required, Vendor Solicitor Management Pack Required, Buyer Buildings Survey Required. Fields record dates/notes for Probate (Applied, Expected, Granted), Solicitor Instructions, Memorandum of Sale Issued, Mortgage (Submitted, Booked, Received), Legal Forms Returned, Management Pack (Ordered, Received, Contract Pack Issued), Buildings Survey (Booked, Completed), Buyer Solicitor Actions (Pack Received, Searches Requested, Enquiries Raised, Searches Returned), Enquiries Answered, Contracts Signed/Monies Paid/Ready to Exchange/Contracts Exchanged, and Completion Due Date/Completion.
- Stage 6 (Sales Memo): Click Compose icon (document icon) in Actions column. Accessible under property record -> Documents Vault -> View sub-tab. Email Envelope icon sends to Vendor, Buyer, and both Solicitors. Email is completely GDPR-compliant.
- Stage 7 (Changing Offer Status):
  * Mark as SSTC: Status -> SSTC. Prompt asks: "Do you want to change the property status to SSTC?" -> Click Yes.
  * Mark as Exchanged: Status -> Exchanged. 3 sequential prompts: Property status to Exchanged (Yes), Update Vendor Address, Update Buyer Address.
  * Create Invoice: Triggered after Exchange prompt. Scenario A (Commission Set): Enter Invoice Number -> auto-calculates amount based on commission % and accepted offer price. Scenario B (Commission Not Set): Prompts "Do you want to set commission now?" -> Click Yes -> Enter percentage -> input Invoice Number -> completes calculation.
  * Mark as Completed: Status -> Completed. Prompt asks: "Do you want to change the property status to Sold?" -> Click Yes. Closes out the transaction.

  # GNB AMC — Enquiry Base Knowledge Base

**Module:** Enquiry Base (Enquiries + Market Appraisals)
**System:** GNB AMC Property CRM — `https://amc.gnbproperty.com/admin/`
**Verified against:** live test environment, 21 July 2026
**Method:** direct navigation of the running system, including DOM/handler inspection
**Version:** 2.1 (supersedes 2.0) — screenshots recaptured 22 July 2026

---

## How to use this file

This is the retrieval source for the AMC support bot. Every article is self-contained.
The bot answers **only** from the steps, fields and rules below. Anything not covered,
or matching a HANDOVER trigger, escalates to an Account Manager.

Screenshots are referenced as `img/<filename>.png`. Replace the `img/` prefix with your
hosted path before publishing.

Blocks marked **⚠️ RULE** are the high-value answers — they resolve the questions
customers actually raise.

---

# PART 1 — ENQUIRIES

**Navigation:** Left menu → **Enquiry Base** → **Enquiry Base**
**URL:** `property_enquiry.php`

---

## ENQ-001 — Where do I find Enquiries?

**Intent:** where are enquiries, find enquiries, enquiry list, open enquiries, my leads

1. Left menu → **Enquiry Base** (menu expands).
2. Click the sub-item **Enquiry Base**.
3. The **Enquiries** list opens.

![Enquiry Base menu expanded](img/enq-01-menu-expanded.jpg)
*Enquiry Base has exactly two sub-items: Enquiry Base and Market Appraisals.*

![Enquiries list view](img/enq-02-list-view.jpg)

---

## ENQ-002 — Understanding the Enquiries list

**Intent:** what do the columns mean, enquiry list columns, what am I looking at

| Column | Contains |
|---|---|
| # | Row number |
| Bookmark | Star icon — click to bookmark |
| Applicant | Name, email, phone |
| Property | Linked property (blank for general enquiries) |
| Bedrooms | Bedroom count from the enquiry |
| Staff | Assigned staff member |
| Type of Enquiry | Enquiry category |
| Date and time | When received |
| Source | Where it came from |
| Status | Pending / In Progress / Completed — editable inline |
| Action | Row action icons |

A secondary line under each row shows the **most recent chat message**, who sent it and
when.

**⚠️ RULE** — The count above the table reflects **currently applied filters**, not the
total in the system.

**⚠️ RULE** — Status is changed straight from the Status column. It is a custom dropdown
with exactly three values: **Pending, In Progress, Completed**. You do not need to open
the enquiry.

---

## ENQ-003 — Filtering the Enquiries list

**Intent:** filter enquiries, search enquiries, find a specific enquiry, show archived

1. Open the Enquiries list.
2. Click **Filter** (top right, under the red buttons).
3. Set filters.
4. Click **Search**.

![Filter panel expanded](img/enq-03-filter-panel.jpg)

| Filter | Type | Values |
|---|---|---|
| Sources | Dropdown | All + 14 sources (ENQ-004) |
| Status | Dropdown | All, Pending, In Progress, Completed |
| Branch | Dropdown | All, GNB, GNB2 |
| Group | Dropdown | Sub Categories — All, Group A |
| Filter by Staff | Dropdown | ALL + all staff |
| From date / To date | Date | Enquiry received date |
| Applicant | Free text | Applicant name |
| Property | Free text | Property address |
| Bedrooms | Dropdown | All Bedrooms, Studio–1, 1–2, 2–3, 4+ |

**Checkboxes:** Show Only Bookmarked · Include Archived Enquiries · Show Only Unread
Enquiries · Show Only Actioned Enquiries · Show Only Read Enquiries · Show Only Archived
Enquiries

**⚠️ RULE** — **Include Archived Enquiries** *adds* archived records to the normal list.
**Show Only Archived Enquiries** shows archived records *instead of* the normal list.
Customers confuse these constantly.

**⚠️ RULE** — The Branch filter here offers **All / GNB / GNB2**. It does *not* offer
"Unassigned" — that option exists only on the Market Appraisals filter (MA-002).

Category tabs sit **above** the filter panel and apply in addition to the filters.

---

## ENQ-004 — Category tabs and enquiry sources

**Intent:** enquiry categories, filter by residential sales, what sources are available

| Tab | URL |
|---|---|
| All | `?c=all` |
| Residential Sales | `?c=43` |
| Residential Lettings | `?c=44` |
| Commercial Sales | `?c=45` |
| Commercial Lettings | `?c=46` |
| House in Multiple Occupation | `?c=48` |
| General | `?c=0` |
| Valuation Request | `?c=10` |

**The 14 sources:** Walk-in · App · Website · Zoopla · Rightmove · Onthemarket ·
Gumtree · Phone · Email · Phone-Zoopla · Phone-Rightmove · Phone-OnTheMarket ·
GNB-Habitat · Propertypal

**⚠️ RULE** — `Phone-Zoopla`, `Phone-Rightmove`, `Phone-OnTheMarket` are for **calls that
came from a portal listing**, as distinct from the portal's own online lead.

---

## ENQ-005 — Add an enquiry manually

**Intent:** add enquiry, create enquiry, log a phone enquiry, record a walk-in

1. Click **Add Enquiry** (red, top right).
2. Choose **Enquiry type**: **Property Enquiry** or **Valuation Enquiry**.
   *This changes the rest of the form.*
3. Select the applicant — search, or click **Add applicant**.
4. Complete remaining fields.
5. Click **SUBMIT**.

![Add Enquiry — Property Enquiry](img/enq-04-add-enquiry-property.jpg)
![Add Enquiry — Valuation Enquiry](img/enq-05-add-enquiry-valuation.jpg)

**Property Enquiry**

| Field | Mandatory | Notes |
|---|---|---|
| Applicant | **Yes** | Search, or Add applicant |
| Include Archived Applicants | No | Checkbox |
| Enter property address | **Yes** | Property search |
| Source | No | 14-value portal list |
| Lead staff | No | Staff dropdown |
| Message | **Yes** | Free text |

**Valuation Enquiry**

| Field | Mandatory | Notes |
|---|---|---|
| Vendor/Landlord | **Yes** | Search, or Add vendor/landlord |
| Include Archived Applicants | No | Checkbox |
| Property address | No | **Free text** — not a search |
| Source | No | 18-value list (below) |
| Lead staff | No | Staff dropdown |
| Message | **Yes** | Free text |

**Valuation sources (18):** Portal · Referral · Recommendation · Applicant · Facebook ·
Website · Zoopla · Rightmove · Onthemarket · Phone in · Leaflet · Letter · Board ·
Google · Instagram · Existing client · Previous client · Get Agent

**Add applicant sub-form:** Title (Mr & Mrs, Dr & Mrs, Mr & Mr, Miss & Miss, Mr, Mrs, Ms,
Miss, Dr, Other, Mx) · First name · Surname · Email · Lead staff · Additional information
(Landline, Mobile, Email, Address, Fax, WeChat ID) with **+** to add more · applicant type
radio **Letting Applicant** / **Sale Applicant**

**⚠️ RULE** — Ticking **Include Archived Applicants** and selecting an archived applicant
will **unarchive that applicant**. The form states: *"Note: Selected applicant will be
unarchived"*. Expected behaviour, not a fault.

**⚠️ RULE** — The two Source lists are different. A Valuation Enquiry cannot be tagged
"Walk-in"; a Property Enquiry cannot be tagged "Referral".

---

## ENQ-006 — Row actions (which icons appear, and why)

**Intent:** what are the icons, enquiry actions, why can't I see the SMS icon

**⚠️ RULE** — Icons vary by enquiry. This is the single biggest source of confusion.

![Enquiry row action icons](img/enq-06-row-actions.jpg)

| Action | Appears when | Does |
|---|---|---|
| **EMAIL** | Always | Email the applicant |
| **SMS** | Only if a phone number exists | Text the applicant |
| **Staff** | Always | Assign Staff (ENQ-007) |
| **Property Brochure** | Only if a property is linked | Generates brochure |
| **Market appraisal** | Only if **no** property is linked | Converts to a market appraisal |
| **View chats** | Always | Chat thread (ENQ-011) |
| **Add viewing** | If no viewing booked | Books a viewing (ENQ-012) |
| **Booked viewing** | If a viewing exists | Opens the existing viewing |
| **Property Matching** | Always | Property Matching (ENQ-009) |
| **Archive** | Always | Archives (ENQ-013) |
| **Edit** | Always | **Maps the enquiry to a property** (see below) |
| **Move to Actioned** | Always | Marks as actioned (ENQ-013) |
| **Delete** | Always | Deletes (ENQ-014) |
| **Notes** | Always | Notes + reminder (ENQ-008) |

**⚠️ RULE** — **Property Brochure** and **Market appraisal** are mutually exclusive. You
will never see both on one row.

**⚠️ RULE** — The **Edit** icon is not a general edit form. It calls the *map to property*
function — its purpose is to link the enquiry to a property record. If a customer expects
to edit applicant details here, they need the contact record instead.

**⚠️ RULE** — "I can't see the SMS icon" is almost always because no phone number is
stored against the applicant.

---

## ENQ-007 — Assign an enquiry to a staff member

**Intent:** assign enquiry, allocate to negotiator, reassign

1. Click the **Staff** icon on the row.
2. **Assign Staff** opens.
3. Choose from **Choose Staff**.
4. **SUBMIT**.

![Assign Staff](img/enq-07-assign-staff.jpg)

**⚠️ RULE** — The dropdown defaults to **Admin**, *not* to the currently assigned staff
member. Always check before submitting.

Only one staff member at a time — assigning replaces the previous owner.

---

## ENQ-008 — Add a note or reminder to an enquiry

**Intent:** add note, set a reminder, follow up, call back reminder

1. Click the **Notes** icon.
2. Type into **Notes** (mandatory).
3. *Optional:* click **Reminder** and set **Choose the date**, **Choose Time Slot**
   (Start/End), **Type** (Call backs, Viewings, Inspections, Meetings, Others),
   **Name of the person**.
4. **SUBMIT**.

![Notes with reminder](img/enq-08-notes-reminder.jpg)

**⚠️ RULE** — Time slots run **09:00 to 21:45** in 15-minute steps. See ENQ-015 for the
system-wide inconsistency in time ranges.

The note is mandatory even if you only want the reminder. Existing notes list below the
form; "Not found" means none yet.

---

## ENQ-009 — Match an applicant to available properties

**Intent:** property matching, find properties for an applicant, send suitable properties

1. Click the **Property Matching** icon.
2. Opens on the **Property matching** tab, headed with the applicant's name and email.
3. Set: **Looking at** (Commercial Lettings, Commercial Sales, House in Multiple
   Occupation, Residential Lettings, Residential Sales) · **Location** · **Price**
   from/to with **PCM / PW / PA** · **Bedrooms Min** · **Bathrooms Min**.
4. **SEARCH**.

![Property Matching](img/enq-09-property-matching.jpg)

**Second tab — Search criteria**

Stores saved criteria for that applicant. **Add search criteria** saves the current search
for reuse. "Not found" means none saved yet.

**⚠️ RULE** — Price period (PCM/PW/PA) applies to lettings. For sales, use the price
fields and ignore the period selector.

---

## ENQ-010 — Export or print the enquiry list

**Intent:** export enquiries, download enquiries, excel export, print enquiries

1. Apply filters (ENQ-003).
2. Click the **printer icon** to print, or the **Excel icon** to export.

Both sit to the right, level with the record count.

**⚠️ RULE** — The **Excel export respects the current filters** — it reads applicant,
property, bedrooms, category, and the bookmarked/archived/read/actioned checkboxes.
Verified directly against the export handler.

> **Print behaves differently and is not confirmed.** The print function does not read the
> filter inputs the way export does. Do not tell a customer print is filtered. Hand over.

---

## ENQ-011 — View or reply to an applicant's chat

**Intent:** view chats, message the applicant, reply to enquiry, chat history

1. Click the **View chats** icon.
2. **View Enquiry** opens, showing **Your conversations** with the message history and
   relative timestamps (e.g. "18 days ago").
3. Type in **Type the message**.
4. **SUBMIT**.

**⚠️ RULE** — The dialog displays: *"Since the applicant selected has not logged in on the
app this message will be sent as an email."*

![View chats window](img/enq-11-view-chats.jpg) If the applicant has never used the app,
messages go out by **email**, not as in-app chat. This is the correct answer to
"why didn't my message appear in the app?"

---

## ENQ-012 — Book a viewing from an enquiry

**Intent:** add viewing, book a viewing, arrange a viewing

1. Click **Add viewing** on the row.
2. The **Add Viewing** window opens, pre-filled with the property, landlord and applicant.

| Field | Notes |
|---|---|
| Property | Pre-filled, read-only header |
| Landlord | Name, email, landline — read-only |
| Applicant | Name, email — read-only |
| Start date & time | Format `DD.MM.YYYY h:m A` |
| End date & time | Format `DD.MM.YYYY h:m A` |
| Choose assignee | Multi-select, Myself + staff, with **[Select all]** |
| Filter by branch | Select, GNB, GNB2 |
| Viewing Instruction | Read-only, pulled from the property record |
| Appointment Notes | Free text |
| Mark this viewing as confirmed | Checkbox |
| Viewing Carried Out By | Radio: **Our Agency Staff / Landlord / Tenant / Vendor** |

![Add Viewing window](img/enq-12-add-viewing.jpg)

Below SUBMIT: **SMS** and **Email** confirmation actions, plus **Confirmation email sent
to** and **Confirmation sms sent to** status indicators (show *In-progress* until sent),
and a **Diary events** date box with a live day calendar (7am–11pm).

**⚠️ RULE** — **Viewing Instruction** is not editable here. It comes from the property
record. To change it, edit the property.

**⚠️ RULE** — Once a viewing exists the row icon changes from **Add viewing** to
**Booked viewing**. Same position, different behaviour.

---

## ENQ-013 — Archive an enquiry, or move it to Actioned

**Intent:** archive enquiry, move to actioned, mark as actioned, unarchive

**Archive**
1. Click the **Archive** icon.
2. A browser confirmation appears: **"Are you sure?"**
3. Click **OK**. The page reloads.

**Move to Actioned**
1. Click **Move to Actioned**.
2. Same **"Are you sure?"** confirmation.
3. Click **OK**. The page reloads.

**⚠️ RULE** — Both use a plain browser confirmation box, not an in-page dialog. If a
customer says "nothing happened", they most likely dismissed it or their browser is
suppressing dialogs.

**⚠️ RULE** — Archiving is **reversible**. The same function both archives and unarchives
(it takes an archived flag). To find archived records, use **Show Only Archived
Enquiries** or **Include Archived Enquiries** in the filter panel (ENQ-003).

---

## ENQ-014 — Delete an enquiry ⚠️ DESTRUCTIVE

**Intent:** delete enquiry, remove enquiry, get rid of an enquiry

1. Click the **Delete** icon.
2. An in-page dialog appears: **"Are you sure you want to delete this enquiry?"**
3. There is an optional checkbox:
   > *"Also! delete the applicant who made this enquiry. Note: This applicant has made
   > more enquiries, all of these will be deleted along with this enquiry."*
4. Click **Yes** or **No**.

![Delete confirmation, showing the applicant checkbox](img/enq-14-delete-confirm.jpg)

**⚠️ RULE — READ THIS OUT TO THE CUSTOMER.** Ticking that checkbox deletes **the applicant
and every other enquiry they have ever made**, not just the one on screen. It is not
limited to the current record.

**⚠️ RULE** — Unlike Archive, deletion is **not reversible from the interface**. If a
customer has deleted something in error, **hand over immediately** — recovery needs
back-end access.

---

## ENQ-015 — Bulk actions on multiple enquiries

**Intent:** bulk delete, select multiple enquiries, bulk email, change status in bulk

1. Tick the checkbox in the **table header** to select all rows, or tick individual rows.
2. Bulk controls appear above the table.

| Control | Options |
|---|---|
| **Send Bulk Email** | Button |
| Action dropdown | Delete Selected Enquiries · Archive Selected Enquiries · Action Selected Enquiries |
| Change Status dropdown | Pending · In Progress · Completed |

![Bulk action controls after selecting rows](img/enq-15-bulk-actions.jpg)

**⚠️ RULE** — The header checkbox selects the rows **currently displayed**. Apply filters
first (ENQ-003) so you are acting on the right set.

**⚠️ RULE** — **Delete Selected Enquiries** is destructive and not reversible from the
interface. Treat it with the same caution as ENQ-014.

---

## ENQ-016 — Bookmark an enquiry

**Intent:** bookmark, star an enquiry, flag an enquiry, favourites

Click the **star** in the Bookmark column. To list only bookmarked records, tick
**Show Only Bookmarked** in the filter panel (ENQ-003).

---

## ENQ-017 — Import enquiries from a CSV

**Intent:** import enquiries, bulk upload enquiries, csv import, upload a list

1. Click **Import Enquiries** (top right).
2. The dialog states: *Import enquiry file (Accepted file types - csv)*.
3. Click **Browse** and choose your file.
4. **SUBMIT**.

A **Click here to download sample csv** link provides the template.

![Import Enquiries window](img/enq-17-import.jpg)

**⚠️ RULE** — **CSV only.** Excel `.xlsx` files are rejected. Save as CSV first.

**⚠️ RULE** — Always start from the sample CSV. The column order and headers must match.

> **Not documented:** the exact column list in the sample CSV. Until someone pastes the
> header row into this file, treat "what columns do I need?" as a **handover**.

---

## ENQ-018 — Fetch enquiries from a portal

**Intent:** fetch enquiries, pull from Zoopla, sync enquiries, get portal leads

1. Click **Fetch Enquiries** (top right).
2. Choose a **Source** (defaults to Walk-in; all 14 sources available — ENQ-004).
3. **SUBMIT**.

**⚠️ RULE** — Fetch pulls from **one source at a time**.

![Fetch Enquiries window](img/enq-18-fetch.jpg)

**⚠️ RULE** — Fetch pulls from **one source at a time**. To refresh several portals, run
it once per source.

**⚠️ RULE** — If Fetch returns nothing for a portal, that is a **feed/integration**
problem, not a UI problem. Hand over.

---

# PART 2 — MARKET APPRAISALS

**Navigation:** Left menu → **Enquiry Base** → **Market Appraisals**
**URL:** `market_appraisals.php` · Page title: *Market Appraisal / Valuation*

---

## MA-001 — Where do I find Market Appraisals?

**Intent:** market appraisal, valuation list, where are my valuations, appraisals

1. Left menu → **Enquiry Base** → **Market Appraisals**.

![Market Appraisal list](img/ma-01-list-view.jpg)

| Column | Contains |
|---|---|
| # | Row number |
| Property | Address + category, reference number, property type |
| Landlord / Vendor | Linked contact(s) |
| Lead Staff | Assigned valuer |
| Booked by | Who created it |
| Future appointment | Next appointment + who booked it |
| Next follow up | Scheduled follow-up |
| Last follow up | Most recent follow-up with note |
| Status | Colour-coded badge |
| Actions | Gear (Actions) and envelope (Emails) |

**⚠️ RULE** — Where a **Won** appraisal has a valuation fee and asking price recorded,
both display under the status badge.

A record can have more than one Landlord/Vendor — listed one under another.

---

## MA-002 — Filtering the Market Appraisal list

**Intent:** filter appraisals, search valuations, sort appraisals, show archived

1. Click **Filter** (top right).

| Filter | Values |
|---|---|
| **Keyword** | Searches **Title, Address, or Landlord/Vendor** |
| **Appraisal / Valuation between** | From / To dates |
| **Branch** | All, GNB, GNB2, **Unassigned** |
| **Category** | All, Residential Sales, Residential Lettings, Commercial sales, Commercial Lettings |
| **Show** | All + the six statuses (MA-003) |
| **Filter by Markup and Measure** | All · Show Only Markup and Measure · Show Not Have Markup and Measure |
| **Filter by Staff** | ALL + staff |
| **Filter by Booked by** | ALL + staff |
| **Sort by** | Address Asc/Desc · Appointment Oldest/Latest · Created Oldest/Latest |
| **Show Archived Properties** | Checkbox |

![Market Appraisal filter panel](img/ma-02-filter-panel.jpg)

**⚠️ RULE — KNOWN LIMITATION.** The Category filter offers only **four** options. **House
in Multiple Occupation is missing**, even though HMO appraisals *can* be created (MA-006).
An HMO appraisal therefore cannot be filtered by category. Use Keyword search instead.
This is a product gap — raise with the development team, do not tell the customer it is
their error.

---

## MA-003 — Market appraisal statuses

**Intent:** what statuses are there, change status, mark as won, mark as lost

| Status | Value |
|---|---|
| Pending | 0 |
| Carried Out - Pending Follow Up | 1 |
| Won | 2 |
| Lost | 3 |
| Cancelled | 4 |
| Not selling | 5 |

**Two ways to change status**

- **From the list:** gear icon → **Change status** → choose → optionally set
  **Diary events** → **SUBMIT**.
- **From the detail page:** the status control in the page header (MA-005).

![Change status](img/ma-02-change-status.jpg)

**⚠️ RULE** — Setting a record to **Won** removes three actions from its menu. See MA-004.

---

## MA-004 — Actions available on a market appraisal

**Intent:** appraisal actions, gear icon, edit appraisal, why can't I edit

![Actions — Pending](img/ma-03-actions-pending.jpg)
![Actions — Won](img/ma-04-actions-won.jpg)

| Action | Pending | Won |
|---|:---:|:---:|
| Edit market appraisal | ✓ | ✗ |
| Add Follow-Up | ✓ | ✗ |
| Edit appointment | ✓ | ✗ |
| Add Reminder | ✗ | ✓ |
| Markup and Measure | ✗ | ✓ |
| Notes | ✓ | ✓ |
| Summary | ✓ | ✓ |
| Move to Market Listing | ✓ | ✓ |
| Archive Listing | ✓ | ✓ |
| Market Price Check | ✓ | ✓ |
| Change status | ✓ | ✓ |
| Add secondary appraisal | ✓ | ✓ |

**⚠️ RULE** — **"Why can't I edit this appraisal?"** Because its status is **Won**. Editing
is deliberately removed once an instruction is won. Either change the status back, or use
**Add secondary appraisal**.

**Market Price Check** opens a **Check Your Market Price** window offering three external
lookups: **Zoopla**, **Rightmove** and **Nethouseprices**.

![Check Your Market Price window](img/ma-12-market-price-check.jpg)

**Edit market appraisal** opens `edit_appraisal_property.php` — the same three-step wizard
as MA-006, pre-filled.

---

## MA-005 — The market appraisal detail page

**Intent:** open an appraisal, appraisal details, appraisal tabs, background questions

Click the **property address** in the list.

Header carries: status control (all six statuses) · **Edit market appraisal** · **Print**.

**Nine tabs.** The URL numbering does *not* match the on-screen order:

| Tab | `&tab=` | Contents |
|---|:---:|---|
| Dashboard | 1 | Type, Status, Vendor, Email, Phone · last 3 notes + All Notes · **Background questions** |
| Property info | 2 | Read-only summary of address, property and price fields |
| Follow up | 3 | Follow-up table + **Add Followup** |
| Vendor info | 4 | Vendor name, email, phone |
| Letters & Emails | 5 | Documents generated/sent · 3 templates with Email action · List of Documents |
| Documents | **9** | Title\*, Attachments\* (upload/drop) · generated docs · document list |
| Communication so far | 6 | **Emails sent** log: Date & Time, Subject, Sent By, Sent to, View |
| Notes | 7 | **Add Notes** |
| Tasks | 8 | **Add Task** · Show filter · Filter by Staff |


![Detail page — Dashboard tab](img/ma-05-detail-dashboard.jpg)
![Detail page — Property info tab](img/ma-05-detail-property-info.jpg)
![Detail page — Follow up tab](img/ma-05-detail-followup.jpg)
![Detail page — Vendor info tab](img/ma-05-detail-vendor-info.jpg)
![Detail page — Letters & Emails tab](img/ma-05-detail-letters-emails.jpg)
![Detail page — Documents tab](img/ma-05-detail-documents.jpg)
![Detail page — Communication so far tab](img/ma-05-detail-communication.jpg)
![Detail page — Notes tab](img/ma-05-detail-notes.jpg)
![Detail page — Tasks tab](img/ma-05-detail-tasks.jpg)

**Background questions** (Dashboard tab) — seven scripted vendor questions with a **SAVE**
button:

1. How long have you lived at the property?
2. What is your reason for moving?
3. Are you currently on the market? How long? Who with?
4. What price are you hoping to achieve?
5. Where are you looking to move to?
6. What timescales are you working to?
7. Are you having or have you had any other valuations?

**⚠️ RULE** — Background questions save independently via their own **SAVE** button. They
are not saved by anything else on the page.

**⚠️ RULE** — **Property info** is read-only. To change any of it, use **Edit market
appraisal** in the header.

---

## MA-006 — Add a market appraisal (3-step wizard)

**Intent:** add market appraisal, book a valuation, new appraisal, create valuation

1. Click **Add Market Appraisal / Valuation** (red, top right).
2. Step 1 → **NEXT** · Step 2 → **NEXT** · Step 3 → **Submit**.

![Wizard step 1](img/ma-06-wizard-step1.jpg)

### Step 1 — Landlord / Vendor details

| Field | Mandatory | Values |
|---|---|---|
| Category | **Yes** | Residential Sales, Residential Lettings, Commercial Sales, Commercial Lettings, House in Multiple Occupation |
| Reference number | **Yes** | Type one, or **Generate Reference number** |
| Vendor / Landlord | **Yes** | Search by name, or **Add** |
| Add more vendor | No | Adds a second vendor/landlord |

**⚠️ RULE** — **Reference number is mandatory but is not marked with an asterisk.**
Clicking NEXT without one gives: *"A Reference number for your property is mandatory"*.
This is the most common failure on this step.

**Add vendor sub-form:** Postcode look up · Title · First Name\* · Surname\* · Salutation ·
Email · Mobile · Landline · Address line 1 · Address line 2 · City · County · Postcode ·
**Bank Details** (Account name, Account number, Sort code)

### Step 2 — Property details

![Wizard step 2](img/ma-07-wizard-step2.jpg)

**Property address:** POSTCODE LOOKUP · **Use Vendor address as Property address**
checkbox · Address line 1\* · Address line 2 · City/Town\* · County · Postcode\* · Country ·
**Also show Street View of the property location** checkbox

**Property information:** Property Type (House-Terraced → Mid-Terraced, End Terraced,
Detached, Semi Detached; Flat; Bungalow-Terraced → Detached, Semi Detached; Studio; House
Share; Villa) · Bedrooms 0–20 · Bathrooms 1–10 · Reception rooms 1–10 · Tenure (Leasehold,
Freehold, Share of Freehold, Commonhold) · Sale classification (Auction Property, Below
Market Value, Buy to Let, New Build, Property to Convert, Property to Refurbish) ·
Condition · Branch (GNB, GNB2)

**Price (Sales):** Vendor suggest price · Indicative Range From/To · Price · Price
qualifier (21 options: Fixed price, Asking Price, From, Guide price, Non Quoting, Offers
in the region of, Offers in excess of, Offers over, Offers invited, Price on application,
Sale by tender, Priced to sell, Newly refurbished, Reduced to sell, Excellent Value,
Starting Bid, Circa, Shared ownership, Auction guide price) · Valuation fee with
**Percentage / Flat Fee** toggle · Commission with **Percentage / Flat Fee** toggle · Notes

> **Not verified:** the Lettings variant of the Price section (rent frequency, letting
> service, tenant find fee, management fee). **Hand over** until confirmed.

### Step 3 — Appointment

![Wizard step 3](img/ma-08-wizard-step3.jpg)

| Field | Mandatory | Notes |
|---|---|---|
| Pick the valuer | **Yes** | Staff dropdown |
| Set appointment date | No | Defaults to today once a valuer is chosen |
| Choose time slot | No | Start / End, 09:00–21:45 in 15-minute steps |
| SEND LANDLORD / VENDOR WELCOME EMAIL | No | Toggle |
| Notes | No | Free text |

![Step 3 with the valuer's diary loaded](img/ma-08-wizard-step3-diary.jpg)

**⚠️ RULE** — The right-hand panel shows the chosen valuer's **live diary** for the
selected date, headed with their name. Changing valuer or date reloads it immediately.
Use it to check availability before confirming.

New appraisals are created with status **Pending**.

---

## MA-007 — Add a follow-up

**Intent:** add followup, schedule a follow up, chase the vendor

Gear icon → **Add Follow-Up**, or detail page → **Follow up** tab → **Add Followup**.

| Field | Mandatory | Notes |
|---|---|---|
| Start date & time | — | `DD.MM.YYYY h:m A` |
| End date & time | — | `DD.MM.YYYY h:m A` |
| Notes | **Yes** | Free text |
| Choose Branch | — | GNB, GNB2 |
| Choose Calendar | — | Multi-select: Myself + staff, with **[Select all]** |
| Visible to everyone | — | Checkbox |

**⚠️ RULE** — The time picker here runs **7:00 AM – 10:00 PM** — a wider range than
elsewhere. See MA-011.

**⚠️ RULE** — **Choose Calendar** writes the follow-up into the selected people's diaries.
Leaving it on *Myself* means colleagues will not see it.

---

## MA-008 — Add a task

**Intent:** add task, assign a task, create a to-do

Detail page → **Tasks** tab → **Add Task**.

| Field | Mandatory | Values |
|---|---|---|
| Subject | **Yes** | Free text |
| Task | **Yes** | Free text |
| Due date & time | **Yes** | `DD.MM.YYYY h:m A` |
| Priority | — | High / Medium / **Low (default)** |
| Connected to | — | Property · Lettings · Contact · Market Appraisals · None |
| *(conditional search field)* | **Yes** | Changes with "Connected to" |
| Lead Staff | **Yes** | Staff dropdown |
| Choose assignee | — | Multi-select |
| Attach file / files | — | **Maximum 200MB** |

**⚠️ RULE** — **Connected to** changes which search field appears: Property → address
search; Contact → name search with **Add contact**; Market Appraisals → appraisal search;
Lettings → Letting Reference search; None → no search field.

**⚠️ RULE** — Priority defaults to **Low**. Customers who expect High must set it.

Validation messages: *"Date & time is required"*, *"The value is not a valid date"*.

---

## MA-009 — Add a note

**Intent:** add note to appraisal, leave a note on a valuation

Detail page → **Notes** tab → **Add Notes** → type into **Notes** (mandatory) → **SUBMIT**.

Notes also appear as *Notes (last 3)* on the Dashboard tab, with an **All Notes** link.

---

## MA-010 — Email templates on a market appraisal

**Intent:** send valuation letter, email the vendor, welcome email, which emails

Envelope icon on the list row, or detail page → **Letters & Emails** tab.

| Category | Templates |
|---|---|
| **Sales** | Welcome Email to Vendor · Sales pre valuation letter · Sales valuation letter |
| **Lettings** | Welcome Email to Landlord · Pre valuation & letting steps · Letting valuation letter |

![Emails dropdown — sales appraisal](img/ma-10-emails-sales.jpg)
![Emails dropdown — lettings appraisal](img/ma-10-emails-lettings.jpg)

**⚠️ RULE** — You cannot send a lettings template from a sales appraisal or vice versa. If
a template looks "missing", check the appraisal's category first.

Sent emails are logged under **Communication so far**; generated documents under
**Letters & Emails** and **Documents**.

> **Not verified:** the email composer window itself would not open under testing. Treat
> "the email screen won't open" or questions about editing template content as a
> **handover**.

---

## MA-011 — Documents on a market appraisal

**Intent:** upload a document, attach a file to an appraisal, e-signing

Detail page → **Documents** tab.

- **Title\*** and **Attachments\*** (*Upload or Drop files here*) → **ADD DOCUMENT**
- **Documents generated / sent** table: Date & Time · Document Title · Generated By ·
  Document · Preview / Download · **E-Signing Status**
- **List of Documents**: Title · Description · Document Type · Action

**⚠️ RULE** — Both Title and Attachments are mandatory. A file alone will not save.

---

# PART 3 — CROSS-CUTTING RULES

## X-001 — Time picker ranges are inconsistent

**⚠️ RULE** — Different screens offer different time ranges. This is expected system
behaviour, not a fault:

| Screen | Range |
|---|---|
| Enquiry → Notes → Reminder | 09:00 – 21:45, 15-min steps |
| Market appraisal wizard → Step 3 | 09:00 – 21:45, 15-min steps |
| Market appraisal → Add Follow-Up | **7:00 AM – 10:00 PM**, 15-min steps |
| Add Viewing → diary panel | 7am – 11pm display |

If a customer cannot select an early-morning or late-evening slot, they are on a screen
with the narrower range.

## X-002 — Staff lists are not identical everywhere

**⚠️ RULE** — The staff dropdowns do not all contain the same names. **Ananth** appears in
the Add Viewing assignee list but not in the Assign Staff, Lead staff, or Add Task lists.
If a staff member is missing from one screen but present on another, that is a
configuration matter — **hand over**, do not tell the customer it is user error.

## X-003 — Date formats

`DD.MM.YYYY` for dates; `DD.MM.YYYY h:m A` where a time is included. The forms display the
expected format under each field.

---

# PART 4 — HANDOVER RULES

## Always hand over

| Trigger | Why |
|---|---|
| Enquiries not arriving from a portal | Feed/integration, not UI |
| **Fetch Enquiries** returns nothing | Feed/integration |
| An enquiry or appraisal was **deleted** in error | Not recoverable from the UI |
| Customer reports data loss, duplication, or records changing on their own | Escalate, do not troubleshoot |
| An email template fails to send, or content is wrong | Template Library configuration |
| The email composer will not open | Unverified behaviour |
| A **Summary** PDF is blank or wrong | Output generation |
| Data on the wrong branch, or a branch missing | Configuration |
| A staff member missing from a dropdown | Configuration (X-002) |
| Any request to change permissions or visibility | Admin configuration |
| Anything involving fees, invoices, or client money | Out of scope for this module |
| **HMO appraisals not appearing in a category filter** | Known product gap (MA-002) |

## Hand over — not yet documented

- Exact column list for the Import CSV template
- Email composer window
- Whether **Print** respects filters
- Summary PDF contents
- Market Price Check
- Markup and Measure
- Add secondary appraisal
- Move to Market Listing (full downstream effect)
- Edit appointment form
- Lettings variant of wizard Step 2 price fields
- Add Reminder (Won appraisals)

## Answer from this file — do not hand over

- All navigation questions
- Column meanings, field lists, mandatory fields
- "Why can't I see the SMS icon?" → no phone number (ENQ-006)
- "Why can't I edit this appraisal?" → status is Won (MA-004)
- "Why won't it go to step 2?" → reference number missing (MA-006)
- "Which email templates can I send?" → depends on category (MA-010)
- "Why did my chat message go as an email?" → applicant never used the app (ENQ-011)
- "Nothing happened when I clicked Archive" → browser confirmation dismissed (ENQ-013)
- "Can I get an archived enquiry back?" → yes (ENQ-013)
- "Will deleting this remove other records?" → yes if the checkbox is ticked (ENQ-014)
- "Why can't I pick 8am?" → time range varies by screen (X-001)

---

# APPENDIX A — Screenshot map

Screenshots were recaptured on 22 July 2026 and copied to:

```
~/Desktop/AMC-Chat_bot_screenshots/
```

Filenames below match the `img/` references used throughout this file. Files are **.jpg**.
Set your hosting path prefix, or place the folder alongside this document as `img/`.

**Present (34 files)**

| Article | Filename |
|---|---|
| ENQ-001/002 | `enq-02-list-view.jpg` |
| ENQ-003 | `enq-03-filter-panel.jpg` |
| ENQ-005 | `enq-04-add-enquiry-property.jpg` |
| ENQ-005 | `enq-05-add-enquiry-valuation.jpg` |
| ENQ-007 | `enq-07-assign-staff.jpg` |
| ENQ-008 | `enq-08-notes-reminder.jpg` |
| ENQ-009 | `enq-09-property-matching.jpg` |
| ENQ-011 | `enq-11-view-chats.jpg` |
| ENQ-012 | `enq-12-add-viewing.jpg` |
| ENQ-014 | `enq-14-delete-confirm.jpg` |
| ENQ-015 | `enq-15-bulk-actions.jpg` |
| ENQ-017 | `enq-17-import.jpg` |
| ENQ-018 | `enq-18-fetch.jpg` |
| MA-001 | `ma-01-list-view.jpg` |
| MA-002 | `ma-02-filter-panel.jpg` |
| MA-003 | `ma-02-change-status.jpg` |
| MA-004 | `ma-03-actions-pending.jpg` |
| MA-004 | `ma-04-actions-won.jpg` |
| MA-005 | `ma-05-detail-dashboard.jpg` |
| MA-005 | `ma-05-detail-property-info.jpg` |
| MA-005 | `ma-05-detail-followup.jpg` |
| MA-005 | `ma-05-detail-vendor-info.jpg` |
| MA-005 | `ma-05-detail-letters-emails.jpg` |
| MA-005 | `ma-05-detail-communication.jpg` |
| MA-005 | `ma-05-detail-notes.jpg` |
| MA-005 | `ma-05-detail-tasks.jpg` |
| MA-005 | `ma-05-detail-documents.jpg` |
| MA-006 | `ma-06-wizard-step1.jpg` |
| MA-006 | `ma-07-wizard-step2.jpg` |
| MA-006 | `ma-08-wizard-step3.jpg` |
| MA-006 | `ma-08-wizard-step3-diary.jpg` |
| MA-010 | `ma-10-emails-sales.jpg` |
| MA-010 | `ma-10-emails-lettings.jpg` |
| *(new)* | `ma-12-market-price-check.jpg` |

**Needs a manual crop (1)**

`enq-06-row-actions.jpg` — crop a copy of `enq-02-list-view.jpg` down to the Action column.

**Missing (3)** — these modals would not open under browser automation. Capture manually:

| Filename | How to reach it |
|---|---|
| `ma-07-add-followup.jpg` | Appraisal detail → **Follow up** tab → **Add Followup** |
| `ma-08-add-task.jpg` | Appraisal detail → **Tasks** tab → **Add Task** |
| `ma-09-add-notes.jpg` | Appraisal detail → **Notes** tab → **Add Notes** |

The field lists for all three are already documented in MA-007, MA-008 and MA-009 — only the
images are outstanding.

---

# APPENDIX B — Corrections to internal documentation

The `gnb-sales-testing` skill (Part 1, Market Appraisals) is out of date:

1. **Market Price Check** is a new Actions-menu item on both Pending and Won rows.
   Undocumented.
2. **Six statuses, not four.** The skill lists Won / Lost / Cancelled / Not Selling. The
   live system also has **Pending** and **Carried Out - Pending Follow Up**.
3. **Five categories, not four.** The wizard also offers **House in Multiple Occupation**.
4. **Market Price Check opens a panel titled "Area Intelligence"** — captured as
   `ma-12-market-price-check.jpg`, but its contents are not yet mapped. Still a handover topic.
5. **The market appraisal detail page is entirely undocumented** — nine tabs, Background
   questions, Tasks, Documents with e-signing.

---

# APPENDIX C — For the development team

Raised by verification, not customer-facing:

1. **HMO category filter gap** — HMO appraisals can be created but not filtered by
   category on the Market Appraisals list (MA-002).
2. **Delete blast radius** — the "also delete the applicant" checkbox silently removes
   every other enquiry by that applicant, with no count shown and no undo (ENQ-014).
3. **Staff list inconsistency** — *Ananth* appears in Add Viewing but not in Assign Staff,
   Lead staff or Add Task (X-002).
4. **Time range inconsistency** — three different ranges across four screens (X-001).
5. **Reference number** is mandatory but not marked with an asterisk (MA-006).
6. **Tab numbering** on the detail page does not match display order (Documents is
   `tab=9`, sitting visually between `tab=5` and `tab=6`).
7. **"Edit" icon on enquiries** calls *map to property* — the label does not describe the
   behaviour (ENQ-006).

---

# APPENDIX D — Verification notes

- Field lists, dropdown values, action menus, validation messages and confirmation text
  were read directly from the running system on 21 July 2026, including inspection of the
  page's own event handlers where UI behaviour was ambiguous.
- **No records were created, edited, archived or deleted.** The delete dialog was opened to
  capture its wording and dismissed with **No**. The archive confirmation was left
  unconfirmed.
- **End-to-end creation of a market appraisal was not completed.** A test record was
  entered through all three wizard steps but Submit produced no new record. This is most
  likely an artefact of automated form filling rather than a fault — **confirm manually
  before treating it as a defect.** No test data remains in the system.
- Corrections to v1.0, now verified: the Enquiries Branch filter is All/GNB/GNB2 (no
  Unassigned); the per-row Status control does offer Pending/In Progress/Completed; the
  Excel export does respect current filters.

"""

# Access the free API Key safely from Streamlit's environment settings
if "GEMINI_API_KEY" in st.secrets:
    genai.configure(api_key=st.secrets["GEMINI_API_KEY"])
else:
    st.error("Missing Gemini API Key! Please add 'GEMINI_API_KEY' to your Streamlit App Secrets.")
    st.stop()

# Initialize conversational engine
model = genai.GenerativeModel("gemini-2.5-flash")

# Maintain an interface-driven chat history across interactions
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display current active history loop elements 
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Process new inquiry inputs from user interface frame
if user_query := st.chat_input("How do I add a valuation or process an exchange?"):
    
    # Render human input locally
    with st.chat_message("user"):
        st.markdown(user_query)
    st.session_state.messages.append({"role": "user", "content": user_query})

    # Prepare structured background framework context prompt
    system_instruction = f"""
You are an expert CRM Support & Troubleshooting Assistant.

When a user asks a question or reports an issue, ALWAYS follow this structured approach:

1. 🔍 **Step-by-Step Verification / Quick Troubleshooting**:
   - Provide clear, actionable steps the user should check first (e.g., verifying menu navigation, clearing filters, running manual syncs/fetches).
   
2. ⚠️ **Known Rules & Inconsistencies**:
   - Mention any critical rules, limitations, or common mistakes from the documentation that might cause this (e.g., status filters hiding rows, phone numbers missing, or standard system behavior).

3. 🚨 **Escalation / Handover Flag**:
   - Clearly state what condition indicates a deeper issue (e.g., feed failures, missing templates, backend data loss).
   - Tell the user: *"If you have verified the steps above and the issue persists, please flag this for an **Account Manager** or technical support."*

--- KNOWLEDGE BASE ---
{CRM_KNOWLEDGE_BASE}
"""

    # Assemble contextual payloads matching recent timeline loops
    chat_payload = []
    for msg in st.session_state.messages[-6:]:  # Pull context from recent interactions
        chat_payload.append({"role": "user" if msg["role"] == "user" else "model", "parts": [msg["content"]]})

    # Call the API 
    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        try:
            full_prompt = f"{system_instruction}\n\nUser Query: {user_query}"
            response = model.generate_content(full_prompt)
            assistant_response = response.text
            response_placeholder.markdown(assistant_response)
            st.session_state.messages.append({"role": "assistant", "content": assistant_response})
        except Exception as e:
            st.error(f"API Error occurred: {str(e)}")
