Give a workshop member a calendar download they can open in their preferred app. Vampiric Calendar turns a list of one-off events into an iCalendar document. A stable event ID lets readers match a later change to the original booking.

## Describe the first booking

`vamp add calendar` finishes without a setup prompt. The helper returns the calendar in memory, so you can serve it directly without a download directory.

Load the workshops that the current member may see. Give each booking a globally unique UID and store it with the record. Keep the time of the last revision in `timestamp`. The event's start and end describe when the workshop happens.

In a Blood test, create a workshop and pass it to the helper from `app/services/vamp_calendar.blood`.

```blood
let workshop = vamp_calendar.Event {
    uid: "workshop-42@club.example",
    timestamp: std.time.parse_rfc3339("2026-06-02T09:00:00Z")?,
    starts_at: std.time.parse_rfc3339("2026-06-18T10:00:00-04:00")?,
    ends_at: std.time.parse_rfc3339("2026-06-18T11:00:00-04:00")?,
    summary: "Field sketching",
    location: "Studio 3",
    url: "https://club.example/workshops/42",
}
let first = extension_feed([workshop.clone()])?
assert first.contains("DTSTART:20260618T140000Z")
```

The exporter converts the supplied offsets to UTC at second precision. Check that the end still falls after the start at that precision. An event defaults to `.Confirmed` with sequence zero. Use `.Tentative` for a provisional date.

## Reschedule or cancel

Keep the UID when the workshop moves. Advance the sequence and revision time whenever the booking changes. Publish only the newest revision of each event in a given document.

```blood
workshop.starts_at = std.time.parse_rfc3339("2026-06-19T10:00:00-04:00")?
workshop.ends_at = std.time.parse_rfc3339("2026-06-19T11:00:00-04:00")?
workshop.timestamp = std.time.parse_rfc3339("2026-06-04T09:00:00Z")?
workshop.sequence = 1
let moved = extension_feed([workshop.clone()])?

workshop.timestamp = std.time.parse_rfc3339("2026-06-05T09:00:00Z")?
workshop.sequence = 2
workshop.status = .Cancelled
let cancelled = extension_feed([workshop])?
```

Compare `moved` and `cancelled`. Both carry the same UID. The cancellation includes `STATUS:CANCELLED` and `TRANSP:TRANSPARENT` and omits the location and URL. Review any remaining summary and description before sharing.

## Serve the download

Return the generated text unchanged with content type `text/calendar; charset=utf-8` and a filename such as `workshops.ics`. Use `private, no-store` for personal responses. For an empty schedule, show an empty state before calling the helper. The exporter rejects empty lists and duplicate UIDs.

A downloaded file reflects the current schedule. Members need a fresh copy to receive changes. Subscription endpoints, invitations and recurrence rules require separate application support.
