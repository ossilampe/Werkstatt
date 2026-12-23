// T12 Lötstation – Hilfsfunktionen für die ESPHome-Oberfläche
// Zwei KSGER-v2-Module mit UART-Firmware (Werkstatt/T12-Loetstation/modul/firmware-uart)
#pragma once
#include <string>
#include <vector>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <algorithm>
#include "esphome/core/hal.h"
#include "esphome/core/log.h"

#include <esp_system.h>

namespace t12 {

// Einstellungen im Modul ($CFG): Standby-Temp, Standby s, Schlafen s, Boost +°C, Boost s, Min, Max
enum { CFG_STBY_T = 0, CFG_STBY_S, CFG_SLEEP_S, CFG_BOOST_T, CFG_BOOST_S, CFG_MIN, CFG_MAX, CFG_N };

struct Kolben {
  // vom Modul gemeldet ($T12,ist,soll,ziel,leistung,modus,fehler,vin_x10,ntc_x10,griff_s,ein,link[,modus_s])
  int ist = 0, soll = 0, ziel = 0, pwr = 0, modus = 0, fehler = 0;
  int vin = 0, ntc = 0, griff = 9999, ein = 0, link = 0;
  int modus_s = -1;           // s seit Beginn der Betriebsart (-1 = Modul-Firmware vor v4)
  uint32_t last = 0;          // millis() der letzten gültigen Zeile
  int cfg[CFG_N] = {0};
  bool cfg_ok = false;        // $CFG empfangen
  bool cfg_geaendert = false; // im RAM geändert, noch nicht gespeichert
  int prof_cfg[3] = {-1, -1, -1};  // vom Spitzenprofil gewünscht: Standby °C, Standby s, Schlafen s (-1 = Modulwert lassen)
  // Wunsch des Bedieners (ESP ist der Chef)
  bool w_ein = false;         // nach Neustart immer AUS
  int code_alt = -1;          // letzter Zustand (für Ansagen)
  bool bereit_gesagt = false; // "Kolben bereit" schon angesagt (Pendeln um den Sollwert -> nicht wiederholen)
  int bereit_ziel = -1;       // Zieltemperatur bei dieser Ansage
  bool boost_ende_gesendet = false;  // "M 2" für diesen Kalt-Boost schon geschickt
  // versetztes Aufheizen: eingeschaltet, wartet aber, bis der andere Kolben fast warm ist
  bool start_frei = false;    // darf heizen (bleibt bis zum Ausschalten)
  bool wartet = false;
  bool aufgewacht = false;    // Griff hat das Modul aus Standby/Schlaf geweckt
  uint32_t start_ms = 0;      // Beginn des Wartens bzw. des Heizens
  int vin_min = 0;            // niedrigste gemeldete Modulspannung seit dem Start (V x10)
  bool spitze_weg = false;    // "keine Spitze" gesehen -> nach dem Einsetzen Profil abfragen
};

inline Kolben K[2];
inline int anzahl = 2;       // 1 oder 2 Kolben (substitution anzahl_kolben)
constexpr int HEISS = 60;     // ab hier gilt die Spitze nach dem Ausschalten als "kühlt ab" (°C)
inline int auswahl = 0;       // 0 = A, 1 = B (Drehgeber stellt diesen Kolben)
// Kalt-Boost (Modus 4) so viele °C vor dem Sollwert beenden -> kaum Überschwingen beim Aufheizen.
// Das Display schickt dann "M 2" (normaler Betrieb); geht schon mit Modul-Firmware v4.
inline int boost_ende = 25;   // °C, im Menü "Boost endet vor Soll" (0 = Modul entscheidet, 10 s)
inline int cfg_kolben = 0;    // Kolben auf der Einstellungsseite

inline bool online(int i) { return K[i].last != 0 && (esphome::millis() - K[i].last) < 2000; }

// ---------------------------------------------------------------- LVGL: nur bei Änderung neu zeichnen
// (jedes set_text / set_style löst sonst ein Neuzeichnen aus - das bremst den Touch)
inline void setze_text(lv_obj_t *o, const char *t) {
  const char *alt = lv_label_get_text(o);
  if (alt != nullptr && strcmp(alt, t) == 0) return;
  lv_label_set_text(o, t);
}
inline uint32_t rgb(lv_color_t c) { return lv_color_to_u32(c) & 0xFFFFFF; }
inline void setze_farbe(lv_obj_t *o, uint32_t hex) {
  if (rgb(lv_obj_get_style_text_color(o, LV_PART_MAIN)) == hex) return;
  lv_obj_set_style_text_color(o, lv_color_hex(hex), 0);
}
inline void setze_bg(lv_obj_t *o, uint32_t hex) {
  if (rgb(lv_obj_get_style_bg_color(o, LV_PART_MAIN)) == hex) return;
  lv_obj_set_style_bg_color(o, lv_color_hex(hex), 0);
}
inline void setze_rahmen(lv_obj_t *o, uint32_t hex) {
  if (rgb(lv_obj_get_style_border_color(o, LV_PART_MAIN)) == hex) return;
  lv_obj_set_style_border_color(o, lv_color_hex(hex), 0);
}
inline void sichtbar(lv_obj_t *o, bool ja) {
  if (lv_obj_has_flag(o, LV_OBJ_FLAG_HIDDEN) != ja) return;
  if (ja) lv_obj_remove_flag(o, LV_OBJ_FLAG_HIDDEN); else lv_obj_add_flag(o, LV_OBJ_FLAG_HIDDEN);
}

// Eine Zeile vom Modul auswerten
inline void zeile(int i, const std::vector<uint8_t> &bytes) {
  std::string s(bytes.begin(), bytes.end());
  while (!s.empty() && (s.back() == '\n' || s.back() == '\r')) s.pop_back();
  Kolben &k = K[i];
  if (s.rfind("$T12,", 0) == 0) {
    int v[12];
    int n = sscanf(s.c_str() + 5, "%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d", &v[0], &v[1], &v[2], &v[3], &v[4],
                   &v[5], &v[6], &v[7], &v[8], &v[9], &v[10], &v[11]);
    if (n < 11) {
      ESP_LOGW("t12", "Modul %c: Zeile unlesbar: %s", 'A' + i, s.c_str());
      return;
    }
    if (k.last != 0 && k.start_frei && k.modus < 2 && v[4] >= 2 && esphome::millis() - k.start_ms > 3000) k.aufgewacht = true;
    k.ist = v[0]; k.soll = v[1]; k.ziel = v[2]; k.pwr = v[3]; k.modus = v[4]; k.fehler = v[5];
    k.vin = v[6]; k.ntc = v[7]; k.griff = v[8]; k.ein = v[9]; k.link = v[10];
    k.modus_s = (n >= 12) ? v[11] : -1;          // ab Modul-Firmware v4
    if (k.vin > 0 && (k.vin_min == 0 || k.vin < k.vin_min)) k.vin_min = k.vin;
    k.last = esphome::millis();
  } else if (s.rfind("$CFG,", 0) == 0) {
    int v[CFG_N];
    if (sscanf(s.c_str() + 5, "%d,%d,%d,%d,%d,%d,%d", &v[0], &v[1], &v[2], &v[3], &v[4], &v[5], &v[6]) == CFG_N) {
      for (int n = 0; n < CFG_N; n++) k.cfg[n] = v[n];
      k.cfg_ok = true;
    }
  } else if (s == "$SAVED") {
    k.cfg_geaendert = false;
    ESP_LOGI("t12", "Modul %c: Einstellungen gespeichert", 'A' + i);
  } else if (!s.empty()) {
    ESP_LOGI("t12", "Modul %c: %s", 'A' + i, s.c_str());
    if (s.rfind("$BOOT", 0) == 0) k.cfg_ok = false;   // Modul neu gestartet -> Einstellungen neu lesen
  }
}

inline std::vector<uint8_t> text(const char *t) { return std::vector<uint8_t>(t, t + strlen(t)); }

// true (einmal je Kalt-Boost), wenn das Display jetzt "M 2" schicken soll
inline bool boost_beenden(int i) {
  Kolben &k = K[i];
  if (k.modus != 4) { k.boost_ende_gesendet = false; return false; }
  if (k.boost_ende_gesendet || !k.w_ein || k.fehler) return false;
  if (boost_ende <= 0 || k.ist + boost_ende < k.soll) return false;
  k.boost_ende_gesendet = true;
  return true;
}

// Beide Kolben sollen nie gleichzeitig aus kalt aufheizen (Spitzenstrom am Netzteil). Wer zuerst eingeschaltet
// wird, heizt; der andere wartet, bis dem ersten höchstens HEIZ_ABSTAND °C fehlen (längstens 45 s).
// Gilt auch, wenn beide Griffe gleichzeitig aus Standby/Schlaf wecken. Ein Kolben, der schon arbeitet,
// wird nie angehalten.
constexpr int HEIZ_ABSTAND = 30;
inline bool heizt_auf(int i) {
  const Kolben &k = K[i];
  if (!k.w_ein || !k.start_frei || !online(i) || k.fehler) return false;
  if (k.modus < 2 && esphome::millis() - k.start_ms > 3000) return false;      // Standby/Schlaf
  return k.ist + HEIZ_ABSTAND < k.soll;
}
inline void start_abstimmen(int i) {
  Kolben &k = K[i];
  if (!k.w_ein) { k.start_frei = k.wartet = k.aufgewacht = false; return; }
  if (k.aufgewacht) {                       // geweckt, während der andere aufheizt -> hinten anstellen
    k.aufgewacht = false;
    if (anzahl == 2 && k.ist + HEIZ_ABSTAND < k.soll && heizt_auf(1 - i)) k.start_frei = false;
  }
  if (k.start_frei) return;
  uint32_t jetzt = esphome::millis();
  bool vorher = k.wartet;
  if (anzahl == 2 && heizt_auf(1 - i)) {
    if (!vorher) { k.wartet = true; k.start_ms = jetzt; }
    if (jetzt - k.start_ms < 45000) return;
  }
  k.wartet = false;
  k.start_frei = true;
  k.start_ms = jetzt;
  if (vorher) ESP_LOGI("t12", "Kolben %c: darf jetzt aufheizen", 'A' + i);
}

// Grund des letzten Starts (Seite System): "Strom war weg" heißt, das Netzteil hat abgeschaltet
inline const char *startgrund() {
  switch (esp_reset_reason()) {
    case ESP_RST_POWERON: return "Strom war weg / eingeschaltet";
    case ESP_RST_BROWNOUT: return "5 V eingebrochen";
    case ESP_RST_PANIC: return "Programmabsturz";
    case ESP_RST_INT_WDT: case ESP_RST_TASK_WDT: case ESP_RST_WDT: return "Programm hing";
    case ESP_RST_SW: return "Neustart / Update";
    default: return "unbekannt";
  }
}

// Befehle an das Modul: Solltemperatur + Ein/Aus (dient zugleich als Lebenszeichen)
inline std::vector<uint8_t> befehl(int i, int soll) {
  Kolben &k = K[i];
  start_abstimmen(i);
  char b[128];
  int n = snprintf(b, sizeof(b), "S %d\nE %d\n", soll, k.w_ein && k.start_frei ? 1 : 0);
  if (online(i) && !k.cfg_ok)
    n += snprintf(b + n, sizeof(b) - n, "G\n");                              // Einstellungen nachfordern
  else if (online(i))
    for (int c = 0; c < 3; c++)                                               // Werte aus dem Spitzenprofil
      if (k.prof_cfg[c] >= 0 && k.cfg[c] != k.prof_cfg[c])
        n += snprintf(b + n, sizeof(b) - n, "C %d %d\n", c, k.prof_cfg[c]);
  return text(b);
}

// Zustandscode: 0 offline, 1 aus, 2 schläft, 3 standby, 4 heizt, 5 bereit, 6 boost, 7 keine Spitze, 8 Fehler, 9 kühlt ab, 10 wartet auf den anderen Kolben
inline int code(int i) {
  const Kolben &k = K[i];
  if (!online(i)) return 0;
  if (k.fehler & 1) return 7;
  if (k.fehler) return 8;
  if (!k.ein) return k.wartet ? 10 : 1;
  switch (k.modus) {
    case 0: return 2;
    case 1: return 3;
    case 3: case 4: return 6;
    default:
      if (abs(k.ist - k.ziel) <= 5) return 5;
      return k.ist > k.ziel ? 9 : 4;
  }
}

// Zustandstext und Farbe für die Kachel
inline const char *status(int i, uint32_t &farbe) {
  const Kolben &k = K[i];
  switch (code(i)) {
    case 0: farbe = 0x8C8C8C; return "NICHT VERBUNDEN";
    // noch heiß nach AUS / Schlafen / Standby: "kühlt ab" anzeigen
    case 1: if (k.ist > HEISS) { farbe = 0x4FC3F7; return "AUS – KÜHLT AB"; }
            farbe = 0x8C8C8C; return "AUS";
    case 2: if (k.ist > HEISS) { farbe = 0x4FC3F7; return "SCHLÄFT – KÜHLT AB"; }
            farbe = 0x7E7EC8; return "SCHLÄFT";
    case 3: if (k.ist > k.ziel + 10) { farbe = 0x4FC3F7; return "STANDBY – KÜHLT AB"; }
            farbe = 0x4A90E2; return "STANDBY";
    case 4: farbe = 0xFF8C00; return "HEIZT";
    case 5: farbe = 0x3CC85A; return "BEREIT";
    case 6: farbe = 0xFF8C00; return "BOOST";
    case 7: farbe = 0xFFC107; return "KEINE SPITZE";
    case 10: farbe = 0xFFC107; return i == 0 ? "WARTET AUF B" : "WARTET AUF A";
    case 9: farbe = 0x4FC3F7; return "KÜHLT AB";
    default:
      farbe = 0xE53935;
      if (k.fehler & 2) return "FEHLER NTC HOCH";
      if (k.fehler & 4) return "FEHLER NTC TIEF";
      if (k.fehler & 8) return "UNTERSPANNUNG";
      return "FEHLER";
  }
}

// Restzeit bis Standby (gelb) bzw. Schlafen (blau) als Anteil 0..1; false = nichts anzeigen
inline bool restzeit(int i, float &anteil, uint32_t &farbe) {
  const Kolben &k = K[i];
  if (!online(i) || !k.ein || !k.cfg_ok || k.modus_s < 0 || k.fehler) return false;
  int gesamt;
  if (k.modus == 2 && k.cfg[CFG_STBY_S] > 0) { gesamt = k.cfg[CFG_STBY_S]; farbe = 0xFFC107; }    // Betrieb -> Standby
  else if (k.modus == 2 || k.modus == 1)     { gesamt = k.cfg[CFG_SLEEP_S]; farbe = 0x4A90E2; }   // -> Schlafen
  else return false;                                                                              // Boost, Schlaf
  if (gesamt <= 0) return false;
  int rest = gesamt - k.modus_s;
  if (rest < 0) rest = 0;
  anteil = (float) rest / gesamt;
  return true;
}

// Kolben "in der Hand": eingeschaltet und Griff innerhalb der letzten s Sekunden bewegt
inline bool in_hand(int i, int s) { return online(i) && K[i].w_ein && K[i].griff < s; }

// ---------------------------------------------------------------- Spitzenprofile
// Aus Home Assistant: /config/www/t12_profile.yaml, Zeilen
//   "- Name, T1, T2, T3[, Standby °C, Standby min, Schlafen min]"
struct Profil {
  std::string name;
  int t[3];
  int cfg[3] = {-1, -1, -1};  // Standby °C, Standby s, Schlafen s (-1 = nicht angegeben)
};
inline std::vector<Profil> profile;
inline int popup = -1;        // Kolben, für den gerade die Profilauswahl offen ist (-1 = keine)

inline std::string trim(const std::string &s) {
  size_t a = s.find_first_not_of(" \t\r\"'");
  size_t b = s.find_last_not_of(" \t\r\"'");
  return a == std::string::npos ? "" : s.substr(a, b - a + 1);
}

// ---- Kopie der Profile im Flash (NVS): gilt, wenn Home Assistant beim Einschalten nicht erreichbar ist
constexpr int PROFIL_MAX = 20;
struct ProfilFlash {
  uint8_t anzahl;
  struct {
    char name[17];
    int16_t t[3];
    int16_t cfg[3];
  } p[PROFIL_MAX];
};
inline esphome::ESPPreferenceObject &profil_pref() {
  static esphome::ESPPreferenceObject pref = esphome::global_preferences->make_preference<ProfilFlash>(0x54313250UL, true);
  return pref;
}
inline ProfilFlash profil_flash_packen() {
  ProfilFlash f;
  memset(&f, 0, sizeof(f));
  f.anzahl = (uint8_t) std::min((int) profile.size(), PROFIL_MAX);
  for (int j = 0; j < f.anzahl; j++) {
    strncpy(f.p[j].name, profile[j].name.c_str(), 16);
    for (int c = 0; c < 3; c++) { f.p[j].t[c] = profile[j].t[c]; f.p[j].cfg[c] = profile[j].cfg[c]; }
  }
  return f;
}
// nur schreiben, wenn sich etwas geändert hat (schont den Flash)
inline void profile_speichern() {
  ProfilFlash neu = profil_flash_packen(), alt;
  if (profil_pref().load(&alt) && memcmp(&neu, &alt, sizeof(neu)) == 0) return;
  if (profil_pref().save(&neu)) esphome::global_preferences->sync();
  ESP_LOGI("t12", "Spitzenprofile im Flash gespeichert (%d)", neu.anzahl);
}
// beim Start: Profile aus dem Flash holen (HA liefert später ggf. neuere)
inline int profile_aus_flash() {
  ProfilFlash f;
  if (!profil_pref().load(&f) || f.anzahl == 0 || f.anzahl > PROFIL_MAX) return 0;
  std::vector<Profil> neu;
  for (int j = 0; j < f.anzahl; j++) {
    Profil q;
    f.p[j].name[16] = 0;
    q.name = f.p[j].name;
    for (int c = 0; c < 3; c++) { q.t[c] = f.p[j].t[c]; q.cfg[c] = f.p[j].cfg[c]; }
    neu.push_back(q);
  }
  profile = neu;
  ESP_LOGI("t12", "%d Spitzenprofile aus dem Flash", f.anzahl);
  return f.anzahl;
}

// Datei auswerten; gibt die Zahl der Profile zurück (alte Liste bleibt bei Fehler erhalten)
inline int profile_laden(const std::string &text) {
  std::vector<Profil> neu;
  size_t pos = 0;
  while (pos < text.size() && (int) neu.size() < PROFIL_MAX) {
    size_t ende = text.find('\n', pos);
    if (ende == std::string::npos) ende = text.size();
    std::string z = trim(text.substr(pos, ende - pos));
    pos = ende + 1;
    if (z.empty() || z[0] == '#') continue;
    if (z[0] == '-') z = trim(z.substr(1));
    size_t k1 = z.find(',');
    if (k1 == std::string::npos) continue;
    Profil p;
    p.name = trim(z.substr(0, k1));
    if (p.name.empty() || p.name.size() > 16) continue;
    int st = -1, sm = -1, sl = -1;
    int n = sscanf(z.c_str() + k1 + 1, " %d , %d , %d , %d , %d , %d", &p.t[0], &p.t[1], &p.t[2], &st, &sm, &sl);
    if (n < 1) continue;
    for (int j = n; j < 3; j++) p.t[j] = p.t[0];
    bool ok = true;
    for (int j = 0; j < 3; j++) if (p.t[j] < 150 || p.t[j] > 450) ok = false;
    if (!ok) continue;
    // optionale Standby-Werte; ungültige oder fehlende bleiben -1 (Modulwert bleibt)
    if (n >= 4 && st >= 100 && st <= 300) p.cfg[0] = st;
    if (n >= 5 && sm >= 0 && sm <= 60) p.cfg[1] = sm * 60;          // 0 = nie Standby
    if (n >= 6 && sl >= 1 && sl <= 120) p.cfg[2] = sl * 60;
    neu.push_back(p);
  }
  if (!neu.empty()) { profile = neu; profile_speichern(); }
  ESP_LOGI("t12", "%d Spitzenprofile geladen", (int) neu.size());
  return (int) neu.size();
}

inline std::string profil_liste() {
  std::string s;
  for (size_t j = 0; j < profile.size(); j++) {
    if (j) s += "\n";
    char b[64];
    snprintf(b, sizeof(b), "%s  (%d °C)", profile[j].name.c_str(), profile[j].t[0]);
    if (profile[j].cfg[0] >= 0) snprintf(b + strlen(b) - 1, sizeof(b) - strlen(b) + 1, " / %d)", profile[j].cfg[0]);
    s += b;
  }
  return s;
}

inline const Profil *profil(int idx) {
  return (idx >= 0 && idx < (int) profile.size()) ? &profile[idx] : nullptr;
}

// Standby-Wünsche des gewählten Profils übernehmen (p = nullptr: Profile aus -> Modulwerte lassen)
inline void profil_cfg(int i, const Profil *p) {
  for (int c = 0; c < 3; c++) K[i].prof_cfg[c] = p ? p->cfg[c] : -1;
}

// true (einmal), wenn das Modul alle Profilwerte übernommen hat -> dauerhaft speichern ("W").
// Danach gilt nur noch, was im Modul steht: von Hand geänderte Werte bleiben auch nach Neustart erhalten.
inline bool profil_uebernommen(int i) {
  Kolben &k = K[i];
  if (!online(i) || !k.cfg_ok) return false;
  bool offen = false;
  for (int c = 0; c < 3; c++) {
    if (k.prof_cfg[c] < 0) continue;
    if (k.cfg[c] != k.prof_cfg[c]) return false;
    offen = true;
  }
  for (int c = 0; c < 3; c++) k.prof_cfg[c] = -1;
  return offen;
}

// Wert kommt gerade aus dem Spitzenprofil?
inline bool cfg_vom_profil(int i, int n) { return n < 3 && K[i].prof_cfg[n] >= 0; }

// Spitzenwechsel: "keine Spitze" und danach wieder eine Spitze -> Kolbennummer, sonst -1
inline int spitzen_wechsel() {
  for (int i = 0; i < anzahl; i++) {
    Kolben &k = K[i];
    if (!online(i)) continue;
    if (k.fehler & 1) { k.spitze_weg = true; continue; }
    if (k.spitze_weg) { k.spitze_weg = false; return i; }
  }
  return -1;
}

// ---------------------------------------------------------------- Drehgeber-Bedienung in den Menüs
// drehen = Zeile wählen (oranger Rahmen) · drücken = Wertzeile bearbeiten (voll orange), drehen ändert
// den Wert über die vorhandenen −/+ Tasten · erneut drücken = fertig. Schalter/Knöpfe/Kacheln: drücken = auslösen.
inline lv_obj_t *nav_scr = nullptr;    // Seite, auf der die Auswahl gilt
inline lv_obj_t *nav_obj = nullptr;    // markierte Zeile / Kachel / Taste
inline int nav_idx = -1;
inline bool nav_zurueck = false;        // eine Ebene zurück per Drehgeber: dort gleich "Zurück" markieren
inline bool nav_edit = false;          // Wert wird gerade eingestellt
constexpr uint32_t NAV_FARBE = 0xFF8C00;
constexpr uint32_t NAV_KACHEL = 0xFFFFFF;     // Rahmen der gewählten Kachel (orange = aktiver Kolben)
constexpr uint32_t NAV_KACHEL_EDIT = 0x5A3000; // Kachel, deren Temperatur gerade eingestellt wird
inline lv_obj_t *nav_kachel[2] = {nullptr, nullptr};   // Kacheln A/B der Hauptseite (on_boot)
inline int nav_kachel_nr(lv_obj_t *o) {
  for (int i = 0; i < 2; i++) if (o != nullptr && o == nav_kachel[i]) return i;
  return -1;
}

inline const char *nav_knopftext(lv_obj_t *b) {
  for (uint32_t i = 0; i < lv_obj_get_child_count(b); i++) {
    lv_obj_t *c = lv_obj_get_child(b, i);
    if (lv_obj_check_type(c, &lv_label_class)) return lv_label_get_text(c);
  }
  return "";
}

// alle bedienbaren Elemente der aktuellen Seite, in der Reihenfolge der YAML (ohne "Zurück")
inline std::vector<lv_obj_t *> nav_liste() {
  std::vector<lv_obj_t *> v;
  lv_obj_t *s = lv_scr_act();
  for (uint32_t i = 0; i < lv_obj_get_child_count(s); i++) {
    lv_obj_t *c = lv_obj_get_child(s, i);
    if (lv_obj_has_flag(c, LV_OBJ_FLAG_HIDDEN) || lv_obj_check_type(c, &lv_label_class)) continue;
    if (lv_obj_check_type(c, &lv_button_class)) {
      if (strstr(nav_knopftext(c), "Zurück") != nullptr) v.insert(v.begin(), c);   // "Zurück" zuerst
      else v.push_back(c);
      continue;
    }
    if (lv_obj_get_child_count(c) > 0) v.push_back(c);   // Zeile oder Kachel
  }
  return v;
}

struct NavTeile { lv_obj_t *minus = nullptr, *plus = nullptr, *knopf = nullptr, *sw = nullptr; };
inline NavTeile nav_teile(lv_obj_t *o) {
  NavTeile t;
  if (lv_obj_check_type(o, &lv_button_class)) { t.knopf = o; return t; }
  std::vector<lv_obj_t *> kn;
  for (uint32_t i = 0; i < lv_obj_get_child_count(o); i++) {
    lv_obj_t *c = lv_obj_get_child(o, i);
    if (lv_obj_check_type(c, &lv_switch_class)) t.sw = c;
    else if (lv_obj_check_type(c, &lv_button_class)) kn.push_back(c);
  }
  if (kn.size() >= 2) { t.minus = kn[0]; t.plus = kn[1]; }   // Reihenfolge in der YAML: − dann +
  else if (kn.size() == 1) t.knopf = kn[0];
  else if (t.sw == nullptr) t.knopf = o;                     // Kachel: selbst anklicken
  return t;
}

inline void nav_rahmen(lv_obj_t *o, bool an) {
  if (an) {
    lv_obj_set_style_border_width(o, 3, 0);
    lv_obj_set_style_border_color(o, lv_color_hex(nav_kachel_nr(o) >= 0 ? NAV_KACHEL : NAV_FARBE), 0);
    lv_obj_set_style_border_opa(o, LV_OPA_COVER, 0);
  } else {
    lv_obj_remove_local_style_prop(o, LV_STYLE_BORDER_WIDTH, 0);
    lv_obj_remove_local_style_prop(o, LV_STYLE_BORDER_COLOR, 0);
    lv_obj_remove_local_style_prop(o, LV_STYLE_BORDER_OPA, 0);
  }
}
inline void nav_voll(lv_obj_t *o, bool an) {
  if (an) lv_obj_set_style_bg_color(o, lv_color_hex(nav_kachel_nr(o) >= 0 ? NAV_KACHEL_EDIT : NAV_FARBE), 0);
  else lv_obj_remove_local_style_prop(o, LV_STYLE_BG_COLOR, 0);
}

inline void nav_reset() {
  if (nav_obj != nullptr) {
    nav_rahmen(nav_obj, false);
    if (nav_edit) nav_voll(nav_obj, false);
  }
  nav_obj = nullptr; nav_idx = -1; nav_edit = false;
  nav_scr = lv_scr_act();
}
// Seite gewechselt (Touch, Zeitablauf …) -> Auswahl der alten Seite löschen
inline bool nav_ist_zurueck(lv_obj_t *o) {
  return lv_obj_check_type(o, &lv_button_class) && strstr(nav_knopftext(o), "Zurück") != nullptr;
}
inline void nav_pruefen() {
  if (nav_scr == lv_scr_act()) return;
  bool zurueck = nav_zurueck;
  nav_zurueck = false;
  nav_reset();
  if (!zurueck) return;
  std::vector<lv_obj_t *> v = nav_liste();              // "Zurück" steht immer vorn; die Hauptseite hat keins
  if (v.empty() || !nav_ist_zurueck(v[0])) return;
  nav_idx = 0; nav_obj = v[0];
  nav_rahmen(nav_obj, true);
}

// Rückgabe: 0 = erledigt, ±1 = Solltemperatur des gewählten Kolbens ändern (Kachel in Bearbeitung)
inline int nav_drehen(int r) {
  nav_pruefen();
  if (nav_edit && nav_obj != nullptr) {
    if (nav_kachel_nr(nav_obj) >= 0) return r > 0 ? 1 : -1;
    NavTeile t = nav_teile(nav_obj);
    lv_obj_t *b = r > 0 ? t.plus : t.minus;
    if (b != nullptr) lv_obj_send_event(b, LV_EVENT_CLICKED, nullptr);
    return 0;
  }
  std::vector<lv_obj_t *> v = nav_liste();
  if (v.empty()) return 0;
  int n = (int) v.size();
  int i = nav_idx < 0 ? (r > 0 ? 0 : n - 1) : ((nav_idx + r) % n + n) % n;   // im Kreis durchlaufen
  if (nav_obj != nullptr) nav_rahmen(nav_obj, false);
  nav_idx = i; nav_obj = v[i];
  nav_rahmen(nav_obj, true);
  return 0;
}

// Rückgabe: 0 = nur gewählt/Bearbeiten begonnen, 1 = Wert fertig (speichern), 2 = Knopf/Kachel ausgelöst
inline int nav_druecken() {
  nav_pruefen();
  if (nav_obj == nullptr) { nav_drehen(1); return 0; }
  int k = nav_kachel_nr(nav_obj);
  if (k >= 0) {
    auswahl = k;
    nav_edit = !nav_edit;
    nav_voll(nav_obj, nav_edit);
    return nav_edit ? 0 : 1;
  }
  NavTeile t = nav_teile(nav_obj);
  if (t.plus != nullptr) {
    nav_edit = !nav_edit;
    nav_voll(nav_obj, nav_edit);
    return nav_edit ? 0 : 1;
  }
  if (t.sw != nullptr) {
    if (lv_obj_has_state(t.sw, LV_STATE_CHECKED)) lv_obj_remove_state(t.sw, LV_STATE_CHECKED);
    else lv_obj_add_state(t.sw, LV_STATE_CHECKED);
    lv_obj_send_event(t.sw, LV_EVENT_VALUE_CHANGED, nullptr);
    return 1;
  }
  if (t.knopf != nullptr) {
    nav_zurueck = nav_ist_zurueck(t.knopf);
    lv_obj_send_event(t.knopf, LV_EVENT_CLICKED, nullptr);
    return 2;
  }
  return 0;
}

// langer Druck: zuerst Bearbeiten beenden (true), sonst false -> eine Ebene zurück
inline bool nav_abbrechen() {
  nav_pruefen();
  if (!nav_edit || nav_obj == nullptr) return false;
  nav_edit = false;
  nav_voll(nav_obj, false);
  return true;
}

// ---------------------------------------------------------------- Rundinstrumente (Anzeige "Rund")
// Zifferblatt 0..450 °C über 270°, Mitte (111,108) im 222x222-Feld; wird nur bei Änderung neu gezeichnet
struct Rund { int ist = -1, soll = -1, pwr = -1; uint32_t farbe = 0; bool gueltig = false; };
inline Rund R[2];
constexpr int RUND_MAX = 450;

inline float rund_winkel(int grad) { return 135.0f + 270.0f * std::min(RUND_MAX, std::max(0, grad)) / RUND_MAX; }

inline void rund_bogen(lv_layer_t *l, int x, int y, int r, int breite, float von, float bis, uint32_t farbe) {
  if (bis - von < 1.0f) return;
  lv_draw_arc_dsc_t d;
  lv_draw_arc_dsc_init(&d);
  d.center.x = x; d.center.y = y;
  d.radius = r; d.width = breite;
  d.start_angle = von >= 360.0f ? von - 360.0f : von;
  d.end_angle = bis >= 360.0f ? bis - 360.0f : bis;
  d.color = lv_color_hex(farbe);
  lv_draw_arc(l, &d);
}
inline void rund_linie(lv_layer_t *l, float x1, float y1, float x2, float y2, int breite, uint32_t farbe, bool rund) {
  lv_draw_line_dsc_t d;
  lv_draw_line_dsc_init(&d);
  d.p1.x = x1; d.p1.y = y1; d.p2.x = x2; d.p2.y = y2;
  d.width = breite; d.color = lv_color_hex(farbe);
  d.round_start = rund; d.round_end = rund;
  lv_draw_line(l, &d);
}
// Strich vom Radius r1 bis r2 beim Winkel w
inline void rund_strich(lv_layer_t *l, int x, int y, float w, int r1, int r2, int breite, uint32_t farbe, bool rund = false) {
  float c = cosf(w * 0.0174533f), s = sinf(w * 0.0174533f);
  rund_linie(l, x + c * r1, y + s * r1, x + c * r2, y + s * r2, breite, farbe, rund);
}

inline void rund_zeichnen(lv_event_t *e) {
  lv_obj_t *o = (lv_obj_t *) lv_event_get_target(e);
  const Rund &r = R[(int) (intptr_t) lv_event_get_user_data(e)];
  lv_layer_t *l = lv_event_get_layer(e);
  lv_area_t a;
  lv_obj_get_coords(o, &a);
  int x = a.x1 + 111, y = a.y1 + 108;

  // Zifferblatt
  lv_draw_rect_dsc_t z;
  lv_draw_rect_dsc_init(&z);
  z.bg_color = lv_color_hex(0x0E0E0E);
  z.radius = LV_RADIUS_CIRCLE;
  lv_area_t k = {x - 92, y - 92, x + 92, y + 92};
  lv_draw_rect(l, &z, &k);

  // Farbring: Grund, Warnbereich ab 400 °C, Ist-Temperatur in der Farbe des Zustands
  rund_bogen(l, x, y, 92, 10, 135, 405, 0x3A3A3A);
  rund_bogen(l, x, y, 92, 10, rund_winkel(400), 405, 0x6E1F1C);
  if (r.gueltig) rund_bogen(l, x, y, 92, 10, 135, rund_winkel(r.ist), r.farbe);

  // Teilung alle 25 °C, Zahlen alle 100 °C
  static const char *const zahl[5] = {"0", "100", "200", "300", "400"};
  for (int t = 0; t <= RUND_MAX; t += 25) {
    bool gross = t % 100 == 0;
    rund_strich(l, x, y, rund_winkel(t), gross ? 72 : 75, 79, gross ? 3 : 1, t >= 400 ? 0xE53935 : (gross ? 0xD0D0D0 : 0x7A7A7A));
  }
  lv_draw_label_dsc_t b;
  lv_draw_label_dsc_init(&b);
  b.font = lv_obj_get_style_text_font(o, LV_PART_MAIN);
  b.color = lv_color_hex(0x9A9A9A);
  b.align = LV_TEXT_ALIGN_CENTER;
  int h = lv_font_get_line_height(b.font);
  for (int n = 0; n < 5; n++) {
    float w = rund_winkel(n * 100) * 0.0174533f;
    int mx = x + (int) lroundf(cosf(w) * 60), my = y + (int) lroundf(sinf(w) * 61);
    lv_area_t f = {mx - 16, my - h / 2, mx + 16, my - h / 2 + h - 1};
    b.text = zahl[n];
    lv_draw_label(l, &b, &f);
  }

  // Leistung: Balken unten zwischen den Enden des Rings
  rund_linie(l, x - 34, y + 66, x + 34, y + 66, 6, 0x333333, true);
  if (r.pwr > 0) rund_linie(l, x - 34, y + 66, x - 34 + 68 * std::min(100, r.pwr) / 100, y + 66, 6, 0xFF8C00, true);

  // Soll = weißer Strich über dem Ring, Ist = roter Zeiger
  rund_strich(l, x, y, rund_winkel(r.soll), 80, 96, 4, 0xFFFFFF);
  if (r.gueltig) rund_strich(l, x, y, rund_winkel(r.ist), 54, 80, 4, 0xFF4B3A, true);
}

inline void rund_setzen(int i, lv_obj_t *o, bool gueltig, int ist, int soll, int pwr, uint32_t farbe) {
  Rund &r = R[i];
  if (r.gueltig == gueltig && r.ist == ist && r.soll == soll && r.pwr == pwr && r.farbe == farbe) return;
  r.gueltig = gueltig; r.ist = ist; r.soll = soll; r.pwr = pwr; r.farbe = farbe;
  lv_obj_invalidate(o);
}

}  // namespace t12
