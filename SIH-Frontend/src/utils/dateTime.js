/**
 * Centralized Date & Time Utilities for RAILBLOCK Frontend (v3.0)
 * 
 * Guarantees:
 * 1. Pure calendar date parsing without timezone offset shifting (never shows 14th when 15th was picked).
 * 2. Proper Indian Standard Time (IST, UTC+05:30) formatting for Indian Railways operations.
 * 3. Consistent timestamp display across form, table, calendar, schedule, and notifications.
 * 4. Temporal interval overlap math for visual Gantt schedule.
 */

const MONTH_NAMES_SHORT = [
  'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
  'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'
];

const MONTH_NAMES_FULL = [
  'January', 'February', 'March', 'April', 'May', 'June',
  'July', 'August', 'September', 'October', 'November', 'December'
];

/**
 * Safely parses YYYY-MM-DD string into numeric parts without Date() timezone shifts.
 */
export function parseDateParts(dateInput) {
  if (!dateInput) {
    const today = getTodayDateString();
    const [y, m, d] = today.split('-').map(Number);
    return { year: y, month: m, day: d };
  }

  const clean = String(dateInput).trim().slice(0, 10);
  const match = clean.match(/^(\d{4})-(\d{2})-(\d{2})$/);
  if (match) {
    return {
      year: parseInt(match[1], 10),
      month: parseInt(match[2], 10),
      day: parseInt(match[3], 10),
    };
  }

  // Fallback
  const d = new Date();
  return { year: d.getFullYear(), month: d.getMonth() + 1, day: d.getDate() };
}

/**
 * Returns today's date in YYYY-MM-DD format (IST timezone).
 */
export function getTodayDateString() {
  const now = new Date();
  // Adjust to IST (UTC + 5.5 hours)
  const utc = now.getTime() + now.getTimezoneOffset() * 60000;
  const istTime = new Date(utc + 330 * 60000);
  const year = istTime.getFullYear();
  const month = String(istTime.getMonth() + 1).padStart(2, '0');
  const day = String(istTime.getDate()).padStart(2, '0');
  return `${year}-${month}-${day}`;
}

/**
 * Formats YYYY-MM-DD as '15 Sep 2026'.
 * Guaranteed ZERO date shifting across any browser or timezone.
 */
export function formatDateDisplay(dateInput, format = 'short') {
  if (!dateInput) return '—';
  const { year, month, day } = parseDateParts(dateInput);
  if (!year || !month || !day) return String(dateInput);

  const mName = format === 'full' 
    ? MONTH_NAMES_FULL[month - 1] 
    : MONTH_NAMES_SHORT[month - 1];

  return `${String(day).padStart(2, '0')} ${mName} ${year}`;
}

/**
 * Formats a UTC ISO timestamp (e.g. 2026-09-15T09:02:00Z) to IST formatted string.
 * Output: '15 Sep 2026, 14:32 IST'
 */
export function formatDateTimeIST(isoStr) {
  if (!isoStr) return '—';
  try {
    const clean = String(isoStr).replace('Z', '+00:00');
    const dt = new Date(clean);
    if (isNaN(dt.getTime())) return String(isoStr);

    // Format using en-IN with Asia/Kolkata timezone
    const formatter = new Intl.DateTimeFormat('en-IN', {
      timeZone: 'Asia/Kolkata',
      day: '2-digit',
      month: 'short',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
      hour12: false,
    });

    const formatted = formatter.format(dt);
    return `${formatted} IST`;
  } catch (e) {
    return String(isoStr);
  }
}

/**
 * Formats time from ISO string to 'HH:mm IST'.
 */
export function formatTimeIST(isoStr) {
  if (!isoStr) return '—';
  try {
    const clean = String(isoStr).replace('Z', '+00:00');
    const dt = new Date(clean);
    if (isNaN(dt.getTime())) return String(isoStr);

    const formatter = new Intl.DateTimeFormat('en-IN', {
      timeZone: 'Asia/Kolkata',
      hour: '2-digit',
      minute: '2-digit',
      hour12: false,
    });

    return `${formatter.format(dt)} IST`;
  } catch (e) {
    return String(isoStr);
  }
}

/**
 * Converts 'HH:mm' string to total minutes past midnight.
 */
export function timeToMinutes(timeStr) {
  if (!timeStr) return 0;
  const match = String(timeStr).match(/(\d{1,2}):(\d{2})/);
  if (!match) return 0;
  return parseInt(match[1], 10) * 60 + parseInt(match[2], 10);
}

/**
 * Converts total minutes past midnight back to 'HH:mm'.
 */
export function minutesToTime(minutes) {
  const norm = ((minutes % 1440) + 1440) % 1440;
  const h = Math.floor(norm / 60);
  const m = norm % 60;
  return `${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}`;
}

/**
 * Checks if two time windows overlap on the same date.
 * Strictly: startA < endB && startB < endA
 */
export function areWindowsOverlapping(startA, endA, startB, endB) {
  let sA = timeToMinutes(startA);
  let eA = timeToMinutes(endA);
  let sB = timeToMinutes(startB);
  let eB = timeToMinutes(endB);

  if (eA <= sA) eA += 1440;
  if (eB <= sB) eB += 1440;

  return sA < eB && sB < eA;
}

/**
 * Calculates overlap duration in minutes.
 */
export function getOverlapMinutes(startA, endA, startB, endB) {
  let sA = timeToMinutes(startA);
  let eA = timeToMinutes(endA);
  let sB = timeToMinutes(startB);
  let eB = timeToMinutes(endB);

  if (eA <= sA) eA += 1440;
  if (eB <= sB) eB += 1440;

  const overlapStart = Math.max(sA, sB);
  const overlapEnd = Math.min(eA, eB);

  return overlapStart < overlapEnd ? overlapEnd - overlapStart : 0;
}
