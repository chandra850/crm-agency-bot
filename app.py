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
    You are an expert CRM Support AI Bot built to assist an estate agency team. 
    Your primary job is to provide accurate, definitive, and step-by-step guidance using ONLY the documentation context provided below.
    If a query cannot be answered by this documentation, politely state that you can only answer questions related to the CRM system guides.

    CRM USER DOCUMENTATION CONTEXT:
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
