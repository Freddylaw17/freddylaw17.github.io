/**
 * UK Christian events: submission form, review tab and public feed.
 * Google Apps Script, run ONCE from the sheet "UK Christian Signature Events 2027":
 *   Extensions > Apps Script > paste this file > Run setupUkEventsForm > allow access.
 * See ukevents/README.md for the full steps.
 *
 * What it makes:
 *  1. A Google Form "Add a UK Christian event" (new event, correction, removal, delete my details).
 *  2. Its responses go to a new tab, renamed "Submissions", with review columns
 *     Status (Pending / Approved / Rejected), Reviewer note, Checked on.
 *  3. The "Public" tab formula is rewritten to: researched events (Events tab) + submissions whose
 *     Status is Approved. Public holds no names, e-mails or roles: only event facts.
 *  4. Triggers: an e-mail to you for every new submission; "Checked on" filled when you set Approved;
 *     a monthly clean-up that blanks submitter name, e-mail and role 24 months after the event
 *     (as the privacy notice on churchmaps.org/ukevents/about/ promises).
 *
 * The site rebuilds every morning from the published CSV of the Public tab
 * (.github/workflows/ukevents-sync.yml), and checks every row before publishing it.
 */

var SUB = 'Submissions';
var PUB = 'Public';
var Q = {
  action: 'What would you like to do?',
  title: 'Event name',
  start: 'First day',
  end: 'Last day (leave blank for a one-day event)',
  times: 'Times (optional)',
  venue: 'Venue and town',
  postcode: 'Venue postcode (optional)',
  nation: 'Where is it?',
  category: 'Type of event',
  who: 'Who can come?',
  cost: 'Cost',
  first: 'Would it suit someone who is new to church?',
  why: 'Short description (up to 400 characters)',
  how: 'How do people join? (up to 200 characters)',
  link: 'Web page for this event (booking or information)',
  organiser: 'Organising church or organisation',
  charity: 'Charity number (optional)',
  website: 'Organiser website (optional)',
  tradition: 'Church tradition or denomination (optional)',
  access: 'Access (optional)',
  under18: 'Is the event mainly for under-18s?',
  safeguarding: 'If yes: does your organisation have a safeguarding policy?',
  change: 'Which listing, and what should change?',
  name: 'Your name (never published)',
  email: 'Your e-mail (never published)',
  role: 'Your role in the organisation (never published)',
  human: 'To show you are a person: what is 3 + 4?',
  agree: 'Confirmation'
};
var CATEGORIES = ['Festival (all-age)', 'Public witness and drama', 'Pilgrimage', 'Arts and music',
  'Worship and prayer night', 'Prayer movement', 'National observance', 'Mission and justice appeal',
  'Open days and heritage', 'Retreat', 'Theology and lectures', 'Youth and students',
  'Leadership and ministry', 'Exhibition and awards', 'Civic and royal service', 'Denominational assembly', 'Other'];

function setupUkEventsForm() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  if (ss.getSheetByName(SUB)) throw new Error('A "Submissions" tab already exists: the form was set up before.');
  var form = FormApp.create('Add a UK Christian event');
  form.setDescription('List a Christian event on churchmaps.org/ukevents, free. Every submission is checked by a person ' +
    'against your own web page, usually within seven days. Your name and e-mail are only used to check the listing ' +
    'and are never published. What we list and how: https://churchmaps.org/ukevents/about/');
  form.setConfirmationMessage('Thank you. We will check your submission against your web page, usually within seven days. ' +
    'Approved events appear on churchmaps.org/ukevents the next morning.');
  form.setAllowResponseEdits(false);
  form.setLimitOneResponsePerUser(false);
  form.setProgressBar(true);

  var action = form.addMultipleChoiceItem().setTitle(Q.action).setRequired(true);
  var pEvent = form.addPageBreakItem().setTitle('About the event');
  form.addTextItem().setTitle(Q.title).setRequired(true)
    .setValidation(FormApp.createTextValidation().requireTextLengthLessThanOrEqualTo(120).build());
  form.addDateItem().setTitle(Q.start).setRequired(true).setIncludesYear(true);
  form.addDateItem().setTitle(Q.end).setIncludesYear(true);
  form.addTextItem().setTitle(Q.times).setHelpText('For example 7.30pm, or 10am to 4pm each day');
  form.addTextItem().setTitle(Q.venue).setRequired(true).setHelpText('A public venue, for example "St Mary\'s Church, Reading". Never a private home.')
    .setValidation(FormApp.createTextValidation().requireTextLengthLessThanOrEqualTo(120).build());
  form.addTextItem().setTitle(Q.postcode)
    .setValidation(FormApp.createTextValidation().requireTextLengthLessThanOrEqualTo(10).build());
  form.addMultipleChoiceItem().setTitle(Q.nation).setRequired(true)
    .setChoiceValues(['England', 'Scotland', 'Wales', 'Northern Ireland', 'UK-wide (many places)']);
  form.addListItem().setTitle(Q.category).setRequired(true).setChoiceValues(CATEGORIES);
  form.addMultipleChoiceItem().setTitle(Q.who).setRequired(true).setChoiceValues([
    'Anyone: public event', 'Anyone: book a place', 'Anyone: at a local church',
    'Mainly church groups; individuals welcome', 'Leaders, workers or scholars (registration)',
    'Delegates only; public gallery or livestream', 'Invitation only; watch on TV or online']);
  form.addMultipleChoiceItem().setTitle(Q.cost).setRequired(true)
    .setChoiceValues(['Free', 'Free (book ahead)', 'Some free, some ticketed', 'Small fee', 'Ticketed']);
  form.addMultipleChoiceItem().setTitle(Q.first).setRequired(true).setChoiceValues(['Yes', 'Partly', 'No']);
  form.addParagraphTextItem().setTitle(Q.why).setRequired(true).setHelpText('What happens and why someone might go. Plain words, no phone numbers or e-mail addresses.')
    .setValidation(FormApp.createParagraphTextValidation().requireTextLengthLessThanOrEqualTo(400).build());
  form.addTextItem().setTitle(Q.how).setRequired(true).setHelpText('For example "Book on our website" or "Just turn up"')
    .setValidation(FormApp.createTextValidation().requireTextLengthLessThanOrEqualTo(200).build());
  form.addTextItem().setTitle(Q.link).setRequired(true).setHelpText('Must show the date, so readers can check it.')
    .setValidation(FormApp.createTextValidation().requireTextIsUrl().build());
  form.addTextItem().setTitle(Q.organiser).setRequired(true);
  form.addTextItem().setTitle(Q.charity).setHelpText('Registered charity number in England and Wales, Scotland (SC…) or Northern Ireland');
  form.addTextItem().setTitle(Q.website).setValidation(FormApp.createTextValidation().requireTextIsUrl().build());
  form.addTextItem().setTitle(Q.tradition).setHelpText('For example Anglican, Baptist, Catholic, Pentecostal, ecumenical');
  form.addCheckboxItem().setTitle(Q.access).setChoiceValues(['Step-free access', 'Hearing loop', 'BSL interpretation',
    'Accessible toilet', 'Livestream or online option', 'Quiet space']);
  form.addMultipleChoiceItem().setTitle(Q.under18).setRequired(true).setChoiceValues(['No', 'Yes']);
  form.addMultipleChoiceItem().setTitle(Q.safeguarding).setChoiceValues(['Yes', 'No']);

  var pChange = form.addPageBreakItem().setTitle('Correction or removal');
  form.addParagraphTextItem().setTitle(Q.change).setRequired(true)
    .setHelpText('Paste the address of the listing on churchmaps.org and tell us what is wrong. For "Remove my details", give the e-mail you used.');

  var pYou = form.addPageBreakItem().setTitle('About you (never published)');
  form.addTextItem().setTitle(Q.name).setRequired(true);
  form.addTextItem().setTitle(Q.email).setRequired(true).setValidation(FormApp.createTextValidation().requireTextIsEmail().build());
  form.addTextItem().setTitle(Q.role).setRequired(true);
  form.addTextItem().setTitle(Q.human).setRequired(true)
    .setValidation(FormApp.createTextValidation().requireNumberEqualTo(7).setHelpText('Please type 7').build());
  form.addCheckboxItem().setTitle(Q.agree).setRequired(true).setChoiceValues([
    'I am allowed to share this on behalf of the organiser, and I have read what churchmaps.org lists and how it handles my details.']);

  action.setChoices([action.createChoice('Add a new event', pEvent), action.createChoice('Correction to a listing', pChange),
    action.createChoice('Remove a listing', pChange), action.createChoice('Remove my details', pChange)]);
  pEvent.setGoToPage(pYou);   // after the event questions, skip the correction page

  form.setDestination(FormApp.DestinationType.SPREADSHEET, ss.getId());
  SpreadsheetApp.flush();
  var sub = null;
  ss.getSheets().forEach(function (sh) {
    var u = sh.getFormUrl();
    if (u && u.indexOf(form.getId()) >= 0) sub = sh;
  });
  if (!sub) throw new Error('Could not find the response tab; open the form, Responses > Link to Sheets, then run finishSetup().');
  finishSetup_(ss, sub, form);
}

function finishSetup_(ss, sub, form) {
  sub.setName(SUB);
  var last = sub.getLastColumn();
  sub.getRange(1, last + 1, 1, 3).setValues([['Status', 'Reviewer note', 'Checked on']]).setFontWeight('bold');
  sub.getRange(2, last + 1, 999, 1).setDataValidation(SpreadsheetApp.newDataValidation()
    .requireValueInList(['Pending', 'Approved', 'Rejected'], true).build());
  sub.setFrozenRows(1);
  writePublicFormula();
  ScriptApp.newTrigger('onSubmission').forSpreadsheet(ss).onFormSubmit().create();
  ScriptApp.newTrigger('purgeOldContacts').timeBased().onMonthDay(1).atHour(6).create();
  PropertiesService.getScriptProperties().setProperty('formUrl', form.getPublishedUrl());
  Logger.log('Form for the public (send this to Claude for config.json form_url): ' + form.getPublishedUrl());
  Logger.log('Form editor: ' + form.getEditUrl());
}

function col_(sub, title) {
  var head = sub.getRange(1, 1, 1, sub.getLastColumn()).getValues()[0];
  var i = head.indexOf(title);
  if (i < 0) throw new Error('Column not found in Submissions: ' + title);
  var a1 = sub.getRange(1, i + 1).getA1Notation().replace(/\d+/, '');
  return "'" + SUB + "'!" + a1 + '2:' + a1;
}

/** Rewrites Public!A2: researched events + approved new-event submissions. Safe to run again. */
function writePublicFormula() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sub = ss.getSheetByName(SUB), pub = ss.getSheetByName(PUB);
  var c = function (t) { return col_(sub, t); };
  var any = c(Q.title);
  var blank = 'IF(LEN(' + any + '),"","")';
  var k = function (v) { return 'IF(LEN(' + any + '),"' + v + '","")'; };
  var ev = '{Events!A2:A, Events!B2:B, Events!K2:K, Events!L2:L, Events!O2:O, Events!C2:C, Events!D2:D, Events!E2:E, ' +
    'Events!F2:F, Events!G2:G, Events!H2:H, Events!I2:I, REGEXREPLACE(Events!J2:J,"[,;]\\s*check\\)",")"), IF(Events!B2:B="","",""), Events!Q2:Q, ' +
    'REGEXREPLACE(Events!R2:R,"\\s*\\((CCNI|OSCR)[^)]*\\)",""), ' +
    'Events!S2:S, Events!U2:U, IF(Events!B2:B="","",""), Events!W2:W, IF(Events!B2:B="","",""), IF(Events!B2:B="","",""), ' +
    'IF(Events!B2:B="","","ChurchMaps research"), IF(Events!B2:B="","","2026-12-24"), Events!AC2:AC}'; // AC = Remarks
  var nation = 'IF(LEFT(' + c(Q.nation) + ',2)="UK","UK-wide",' + c(Q.nation) + ')';
  var su = '{' + [blank, c(Q.title), 'TEXT(' + c(Q.start) + ',"yyyy-mm-dd")',
    'TEXT(IF(' + c(Q.end) + '="",' + c(Q.start) + ',' + c(Q.end) + '),"yyyy-mm-dd")', k('Given by organiser'),
    c(Q.who), c(Q.cost), c(Q.first), c(Q.how), c(Q.category), c(Q.tradition), nation, c(Q.venue), c(Q.postcode),
    c(Q.why), c(Q.organiser), c(Q.charity), c(Q.website), c(Q.link), c(Q.link), c(Q.access), c(Q.under18),
    k('Organiser'), 'TEXT(' + c('Checked on') + ',"yyyy-mm-dd")', blank].join(', ') + '}';
  var ok = '(' + c('Status') + '="Approved")*(' + c(Q.action) + '="Add a new event")' +
    '*((' + c(Q.under18) + '="No")+(' + c(Q.safeguarding) + '="Yes")>0)';
  var f = '=LET(a, FILTER(' + ev + ', Events!B2:B<>""), IF(SUMPRODUCT(' + ok + ')=0, a, VSTACK(a, FILTER(' + su + ', ' + ok + '))))';
  pub.getRange('A2').setFormula(f);
}

/** E-mails you a short note for every new submission. */
function onSubmission(e) {
  var v = e && e.namedValues ? e.namedValues : {};
  var what = (v[Q.action] || [''])[0], title = (v[Q.title] || [''])[0];
  var url = SpreadsheetApp.getActiveSpreadsheet().getUrl();
  MailApp.sendEmail(Session.getEffectiveUser().getEmail(), 'UK events: ' + what + (title ? ' – ' + title : ''),
    'A new submission is waiting in the Submissions tab.\n\nCheck it against the organiser\'s web page, then set Status to ' +
    'Approved or Rejected. Approved events go live the next morning.\n\n' + url);
}

/** When Status is set to Approved, fill "Checked on" with today's date. */
function onEdit(e) {
  var sh = e.range.getSheet();
  if (sh.getName() !== SUB || e.range.getRow() < 2) return;
  var head = sh.getRange(1, 1, 1, sh.getLastColumn()).getValues()[0];
  if (e.range.getColumn() !== head.indexOf('Status') + 1) return;
  var cell = sh.getRange(e.range.getRow(), head.indexOf('Checked on') + 1);
  if (e.value === 'Approved' && !cell.getValue()) cell.setValue(new Date());
}

/** Monthly: blank submitter name, e-mail and role 24 months after the event (or after submission). */
function purgeOldContacts() {
  var sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SUB);
  if (!sh || sh.getLastRow() < 2) return;
  var data = sh.getDataRange().getValues(), head = data[0];
  var iT = head.indexOf('Timestamp'), iS = head.indexOf(Q.start), iE = head.indexOf(Q.end);
  var wipe = [Q.name, Q.email, Q.role].map(function (t) { return head.indexOf(t); });
  var cutoff = new Date(); cutoff.setMonth(cutoff.getMonth() - 24);
  for (var r = 1; r < data.length; r++) {
    var d = data[r][iE] || data[r][iS] || data[r][iT];
    if (d instanceof Date && d < cutoff) wipe.forEach(function (i) { if (i >= 0 && data[r][i]) sh.getRange(r + 1, i + 1).setValue(''); });
  }
}
