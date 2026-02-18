# QRVerse "Scan & Go" Theme Documentation

## Overview
Fast, minimal, QR-first UI with dark theme, yellow accents, and instant visual feedback.

---

## Color Palette

### Primary Colors
- **Dark Background**: `#0a0e27` - Main background
- **Card Background**: `#1a1f3a` - Card/container background
- **Hover Dark**: `#252d4a` - Hover state background
- **Border**: `#2a2f4a` - Card and element borders

### Accent Colors
- **Yellow (Primary Accent)**: `#ffd700` - Highlights, active states, CTAs
- **Yellow (Bright)**: `#ffeb3b` - Hover states for yellow elements
- **Neon Green (Success)**: `#00ff41` - Success actions, QR scan success
- **Red (Error)**: `#ff4444` - Errors, delete actions, failed QR scans

### Text Colors
- **White**: `#ffffff` - Primary text
- **Gray**: `#b0b8cc` - Secondary text, muted content

---

## Key Design Elements

### 1. Navigation Bar (`.qrv-navbar`)
- Dark background with yellow brand text
- Minimal layout with centered main nav items
- **"Scan" button** highlighted with yellow gradient (QR-first!)
- User dropdown on right
- Responsive mobile hamburger menu

### 2. Cards (`.card`, `.card-highlight`)
- Dark background with subtle border
- Yellow accent border on hover
- Smooth transition animations
- Optional `.card-highlight` class for emphasis

### 3. Stat Cards (`.stat-card`)
- Yellow text for numbers
- Gradient background
- Icon-based visual hierarchy
- Centered text layout

### 4. Buttons
- **Yellow CTA**: `.qrv-btn-yellow` - Primary actions
- **Green Success**: `.btn-success` - Confirmation actions
- **Red Danger**: `.btn-danger` - Delete actions
- Rounded corners, shadow effects, smooth transitions

### 5. QR Scanner
- Full-screen QR reader with yellow dashed border
- Success feedback: Green flash with checkmark
- Error feedback: Red shake with X icon
- Instant visual response (no delays)

### 6. Alerts
- Color-coded with semi-transparent backgrounds
- Success (green), Error (red), Warning (yellow), Info (blue)
- Auto-dismiss after 4 seconds
- Dismissible with close button

### 7. Badges
- Updated colors for status/role badges
- Subtle background with matching text color
- Border for additional definition

### 8. Tables
- Yellow header text
- Hover highlight with yellow background
- Smooth row transitions

### 9. Leaderboard
- Rank 1: Gold with yellow border
- Rank 2: Silver with gray border
- Rank 3: Bronze with brown border

---

## Typography

**Font**: Poppins (Google Fonts)
- Clean, modern, minimal aesthetic
- Applied globally to all elements

### Heading Styles
- **H1**: Gradient text (white → yellow), 2.5rem
- **H2**: With bottom border, 1.8rem
- **H3**: Standard white, 1.3rem

---

## Interactive Elements

### Smooth Transitions
- Cards fade in on page load
- All hover states have 0.3s transitions
- Buttons scale slightly on hover

### Fast Feedback
- Loading spinner with yellow indicator
- Toast notifications (bottom-right)
- Success/Error overlays (full-screen)

### Form Validation
- Input focus: Yellow border + glow
- Dark background with white text
- Placeholder text is gray

---

## Responsive Design

### Mobile Optimizations
- Centered navigation on smaller screens
- Collapsed cards with proper spacing
- Reduced font sizes for readability
- Touch-friendly button sizing

### Breakpoints
- **768px and below**: Mobile adjustments
- Navigation centered
- Reduced padding/margins
- Adjusted stat cards layout

---

## CSS Classes Reference

### Theme Classes
```css
.qrv-navbar         /* Main navigation */
.qrv-brand          /* Logo/brand text */
.qrv-nav-link       /* Navigation links */
.qrv-highlight      /* Yellow highlight (Scan button) */
.qrv-btn-yellow     /* Yellow button style */
.qrv-btn-success    /* Green success button */
.qrv-footer         /* Footer styling */
.qrv-main           /* Main content area */
```

### Card Variants
```css
.card               /* Standard card */
.card-highlight     /* Card with yellow border */
.stat-card          /* Statistics card */
.event-card         /* Event listing card */
.leaderboard-rank-1/2/3  /* Leaderboard entries */
```

### Feedback Classes
```css
.qr-success-feedback  /* Green QR success overlay */
.qr-error-feedback    /* Red QR error overlay */
.fade-in             /* Fade-in animation */
.pulse              /* Pulse animation */
```

### Utility Classes
```css
.text-yellow        /* Yellow text */
.text-green         /* Green text */
.text-red           /* Red text */
.bg-success-light   /* Light green background */
.bg-error-light     /* Light red background */
.bg-warning-light   /* Light yellow background */
```

---

## JavaScript Enhancements

### New Functions
- `showSuccessFeedback(message)` - Green full-screen success overlay
- `showErrorFeedback(message)` - Red full-screen error overlay
- `initQRFeedback()` - Listen for QR scan events
- `initSmoothTransitions()` - Fade-in animations on page load

### Event Listeners
```javascript
// Dispatch these custom events from QR scanner:
document.dispatchEvent(new CustomEvent('qr-scan-success', {
    detail: { message: 'Attendance Marked' }
}));

document.dispatchEvent(new CustomEvent('qr-scan-error', {
    detail: { message: 'Invalid QR Code' }
}));
```

---

## Usage Examples

### Yellow Highlight Button
```html
<a href="#" class="btn qrv-btn-yellow">
    <i class="fas fa-camera me-1"></i>Scan QR
</a>
```

### Card with Yellow Border
```html
<div class="card card-highlight">
    <div class="card-header">Event Details</div>
    <div class="card-body">Content here</div>
</div>
```

### Stat Card
```html
<div class="stat-card">
    <div class="stat-icon">
        <i class="fas fa-calendar"></i>
    </div>
    <div class="stat-number">24</div>
    <div class="stat-label">Total Events</div>
</div>
```

### QR Success Feedback
```javascript
document.dispatchEvent(new CustomEvent('qr-scan-success', {
    detail: { message: 'Check-in Successful!' }
}));
```

---

## Best Practices

1. **Use Yellow Sparingly**: Reserve for primary CTAs and highlights
2. **Maintain Contrast**: White text on dark backgrounds for readability
3. **Fast Feedback**: Instant visual response to user actions
4. **Minimal Design**: Keep interfaces clean and focused
5. **Mobile-First**: Test on mobile devices frequently
6. **Accessibility**: Ensure sufficient color contrast ratios
7. **Performance**: Use CSS transitions instead of JavaScript animations

---

## Browser Support

- Chrome/Edge 90+
- Firefox 88+
- Safari 14+
- Mobile Safari (iOS 14+)
- Android Chrome 90+

---

## File References

- **CSS**: `static/css/style.css` - All theme styles
- **HTML**: `templates/base.html` - Navigation and layout
- **JS**: `static/js/main.js` - Interactive feedback

---

## Future Enhancements

- [ ] Dark mode toggle (if needed)
- [ ] Custom theme builder
- [ ] Accessibility improvements (WCAG AA compliance)
- [ ] Animation performance optimization
- [ ] PWA styling for mobile experience

---

**Version**: 1.0  
**Last Updated**: December 27, 2025  
**Theme Name**: "Scan & Go"
