<?php
/* Receiver for the office PC sync script. POST JSON {rows:[[id,name,dept,'YYYY-MM-DD','HH:MM','HH:MM'],...]}
   Header:  X-Sync-Key: <sync key>  (or Authorization: Bearer)   (key is created in Admin > Auto-sync; only its hash is stored) */
require __DIR__ . '/lib.php';
header('Content-Type: application/json'); header('Cache-Control: no-store');
function bye($c, $ok, $msg, $x = []) { http_response_code($c); echo json_encode(['ok' => $ok, 'msg' => $msg] + $x); exit; }
if ($_SERVER['REQUEST_METHOD'] !== 'POST') bye(405, 0, 'POST only.');
$S = rj('sync.json', null);
$k = trim((string)($_SERVER['HTTP_X_SYNC_KEY'] ?? ''));
if ($k === '' && preg_match('/^Bearer\s+(\S+)$/', (string)($_SERVER['HTTP_AUTHORIZATION'] ?? $_SERVER['REDIRECT_HTTP_AUTHORIZATION'] ?? ''), $mm)) $k = $mm[1];
if (!$S || empty($S['h']) || $k === '' || !hash_equals($S['h'], hash('sha256', $k))) { usleep(500000); bye(401, 0, 'Bad key.'); }
if (isset($S['on']) && !$S['on']) bye(403, 0, 'Auto-sync is switched off in the admin panel.');
$raw = file_get_contents('php://input');
if (strlen($raw) > 4000000) bye(413, 0, 'Too large.');
$in = json_decode($raw, true);
if (!is_array($in) || !is_array($in['rows'] ?? null)) bye(400, 0, 'Bad data.');
function c($s, $n) { $s = (string)$s; return function_exists('mb_substr') ? mb_substr($s, 0, $n) : substr($s, 0, $n); }
$new = [];
foreach ($in['rows'] as $r) {
  if (!is_array($r) || count($r) < 6) continue;
  $d = substr((string)$r[3], 0, 10);
  if (!preg_match('/^\d{4}-\d{2}-\d{2}$/', $d)) continue;
  $t = function ($v) { return preg_match('/^(\d{1,2}):(\d{2})/', (string)$v, $q) ? str_pad($q[1], 2, '0', STR_PAD_LEFT) . ':' . $q[2] : ''; };
  $id = trim((string)$r[0]); if ($id === '') continue;
  $new[] = [is_numeric($id) ? (int)$id : c($id, 30), c(trim((string)$r[1]), 80), c(trim((string)$r[2]) ?: 'General', 40), $d, $t($r[4]), $t($r[5])];
}
if (!$new) bye(400, 0, 'No valid rows.');
$old = rj('live.json', ['rows' => []]);
$mm = []; foreach ($old['rows'] as $r) $mm[$r[0] . '|' . $r[3]] = $r;
$chg = 0; foreach ($new as $r) { $key = $r[0] . '|' . $r[3]; if (!isset($mm[$key]) || $mm[$key] !== $r) $chg++; $mm[$key] = $r; }
$rows = prune_rows(array_values($mm));
if (!$rows) bye(400, 0, 'All rows are older than the months kept for live data.');
if (!wj('live.json', ['at' => time(), 'rows' => $rows])) bye(500, 0, 'Could not write the data folder.');
$S['last'] = time(); $S['n'] = count($new); wj('sync.json', $S);
bye(200, 1, 'Saved.', ['received' => count($new), 'changed' => $chg, 'total' => count($rows)]);
