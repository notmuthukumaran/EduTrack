const attendanceOptions = [
  { value: "gps", label: "GPS Only" },
  { value: "gps_qr", label: "GPS + QR Code" },
];

export const settingsSections = [
  {
    id: "branding",
    title: "Institute Branding",
    fields: [
      { name: "institute_name", label: "Institute Name" },
      { name: "tagline", label: "Tagline" },
      { name: "logo", label: "Institute Logo", type: "file" },
      { name: "cover_image", label: "Cover Image", type: "file" },
      { name: "favicon", label: "Favicon", type: "file" },
      { name: "primary_color", label: "Primary Colour", type: "color" },
      { name: "secondary_color", label: "Secondary Colour", type: "color" },
    ],
  },
  {
    id: "contact",
    title: "Contact Information",
    fields: [
      { name: "address", label: "Address", type: "textarea" },
      { name: "phone", label: "Phone Number", type: "tel" },
      { name: "alternate_phone", label: "Alternate Phone", type: "tel" },
      { name: "email", label: "Email", type: "email" },
      { name: "website", label: "Website", type: "url" },
      { name: "whatsapp_number", label: "WhatsApp Number", type: "tel" },
      { name: "google_maps_url", label: "Google Maps URL", type: "url" },
      { name: "instagram_url", label: "Instagram URL", type: "url" },
      { name: "linkedin_url", label: "LinkedIn URL", type: "url" },
    ],
  },
  {
    id: "attendance",
    title: "Attendance Configuration",
    fields: [
      {
        name: "check_in_method",
        label: "Check-in Method",
        type: "select",
        options: attendanceOptions,
      },
      {
        name: "check_out_method",
        label: "Check-out Method",
        type: "select",
        options: attendanceOptions,
      },
      {
        name: "qr_refresh_interval",
        label: "QR Refresh Interval (Seconds)",
        type: "number",
        min: 15,
        max: 120,
      },
      {
        name: "gps_accuracy_limit",
        label: "GPS Accuracy Limit (Metres)",
        type: "number",
        min: 10,
        max: 100,
      },
    ],
  },
  {
    id: "timings",
    title: "Institute Timings",
    fields: [
      { name: "opening_time", label: "Opening Time", type: "time" },
      { name: "closing_time", label: "Closing Time", type: "time" },
      { name: "lunch_start_time", label: "Lunch Start", type: "time" },
      { name: "lunch_end_time", label: "Lunch End", type: "time" },
      { name: "morning_session_name", label: "Morning Session Name" },
      { name: "afternoon_session_name", label: "Afternoon Session Name" },
    ],
  },
  {
    id: "receipts",
    title: "Fees and Receipts",
    fields: [
      { name: "receipt_prefix", label: "Receipt Prefix" },
      { name: "receipt_footer", label: "Receipt Footer", type: "textarea" },
      { name: "payment_instructions", label: "Payment Instructions", type: "textarea" },
      { name: "upi_id", label: "UPI ID" },
      { name: "payment_qr", label: "Payment QR Code", type: "file" },
      { name: "authorized_signature", label: "Authorized Signature", type: "file" },
      { name: "institute_seal", label: "Institute Seal", type: "file" },
    ],
  },
  {
    id: "reports",
    title: "Report Configuration",
    fields: [
      { name: "report_header", label: "Report Header" },
      { name: "report_footer", label: "Report Footer", type: "textarea" },
    ],
  },
  {
    id: "learning",
    title: "Learning Configuration",
    fields: [
      {
        name: "default_presentation_duration",
        label: "Default Presentation Duration (Minutes)",
        type: "number",
        min: 1,
        max: 120,
      },
      {
        name: "allow_late_task_submission",
        label: "Allow Late Task Submission",
        type: "checkbox",
      },
      {
        name: "allow_late_presentation_submission",
        label: "Allow Late Presentation Submission",
        type: "checkbox",
      },
    ],
  },
];