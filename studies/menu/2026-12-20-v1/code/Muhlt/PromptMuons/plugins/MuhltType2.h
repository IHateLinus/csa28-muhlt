// Type 2 of the design (DESIGN.md item 2), V3 of MuhltPromptMuons (22 Dec 2026). A. Yagil: port type 2 into the menu code, no release L2
// modules as stand-ins (via the master 14:0x PT); plan studies/menu/2026-12-22-type2/PLAN.md agreed 18:22 PT ("yes to muhlt plan").
// Every step is a copy of the python named, studies/io-match:
//   segments, pairs, windows, curvature fit   2026-12-15-light-standalone-build/code/light_sa.py (segments, same_event_pairs, pair_values, curvature)
//   chi2 cut 20 for |k| > 0.1 in |eta| cells 0-7, else 10        2026-12-16-standalone-redesign/code/sa.py (good_pairs, CB)
//   candidates, group 'support'                                  sa.py build
//   SA pT > 3, L1 standalone match, track pairs                  2026-12-17-sa-with-track/code/objects.py
//   track search, box f = 2, one track used once                 2026-12-17-sa-with-track/code/cone.py pick and count.py objs
// Tables: studies/menu/2026-12-22-type2/out/type2_tables.txt (export_tables.py, equal to the npz bit for bit). Computed in double.
#pragma once
#include <algorithm>
#include <array>
#include <functional>
#include <cmath>
#include <cstdlib>
#include <fstream>
#include <map>
#include <numeric>
#include <set>
#include <sstream>
#include <string>
#include <vector>
#include "FWCore/Utilities/interface/Exception.h"

namespace muhlt2 {
  constexpr int NP = 35, NETA = 25;
  inline double wrap(double x) { x = std::fmod(x + M_PI, 2 * M_PI); if (x < 0) x += 2 * M_PI; return x - M_PI; }  // python (x + pi) % (2 pi) - pi
  inline int cell(double eta) { return std::min(int(std::abs(eta) / 0.1), NETA - 1); }
  inline double cubic(const double* g, double u) { return (std::isfinite(g[0]) ? g[0] : 0.) * u + (std::isfinite(g[1]) ? g[1] : 0.) * u * u + (std::isfinite(g[2]) ? g[2] : 0.) * u * u * u; }  // nan_to_num(g)

  struct Tables {
    double A[NP][NETA][3][3], C1[NP][NETA][3][3], W[NP][NETA][6], g[9][NETA][3], tw[3][3][3];
    bool use[NP] = {}; int pid[9][9];
    double floor[3], chi2[4], time[3], sa[3], trk[3], reg[2], ptb[2];
    void read(const std::string& name) {
      for (auto& a : pid) for (int& v : a) v = -1;
      for (auto* p : {&A[0][0][0][0], &C1[0][0][0][0]}) std::fill(p, p + NP * NETA * 9, std::nan(""));
      std::fill(&g[0][0][0], &g[0][0][0] + 9 * NETA * 3, std::nan(""));
      std::ifstream f(name); if (!f) throw cms::Exception("MuhltType2") << "cannot read " << name;
      std::string line; int nCell = 0, nBend = 0, nTw = 0, nPair = 0;
      auto vals = [](std::istringstream& s) { std::vector<double> v; std::string t; while (s >> t) v.push_back(std::strtod(t.c_str(), nullptr)); return v; };  // strtod reads "nan"
      std::map<std::string, double*> sc{{"FLOOR", floor}, {"CHI2", chi2}, {"TIME", time}, {"SA", sa}, {"TRK", trk}, {"REG", reg}, {"PTB", ptb}};
      std::map<std::string, size_t> ns{{"FLOOR", 3}, {"CHI2", 4}, {"TIME", 3}, {"SA", 3}, {"TRK", 3}, {"REG", 2}, {"PTB", 2}};
      std::set<std::string> seen;
      while (std::getline(f, line)) {
        if (line.empty() || line[0] == '#') continue;
        std::istringstream s(line); std::string k; s >> k;
        if (sc.count(k)) { auto v = vals(s); if (v.size() != ns[k]) throw cms::Exception("MuhltType2") << "bad line " << line; std::copy(v.begin(), v.end(), sc[k]); seen.insert(k); }
        else if (k == "PAIRS") { int n; s >> n; if (n != NP) throw cms::Exception("MuhltType2") << "pair types " << n; }
        else if (k == "PAIR") { int p, a, b, u; s >> p >> a >> b >> u; pid[a][b] = p; use[p] = u; ++nPair; }
        else if (k == "CELL") { int p, e; s >> p >> e; auto v = vals(s); if (v.size() != 24) throw cms::Exception("MuhltType2") << "bad cell " << line;
          for (int i = 0; i < 9; ++i) { A[p][e][i / 3][i % 3] = v[i]; C1[p][e][i / 3][i % 3] = v[9 + i]; } for (int i = 0; i < 6; ++i) W[p][e][i] = v[18 + i]; ++nCell; }
        else if (k == "BEND") { int st, e; s >> st >> e; auto v = vals(s); for (int i = 0; i < 3; ++i) g[st][e][i] = v[i]; ++nBend; }
        else if (k == "TWIN") { int r, b; s >> r >> b; auto v = vals(s); for (int i = 0; i < 3; ++i) tw[r][b][i] = v[i]; ++nTw; }
        else throw cms::Exception("MuhltType2") << "unknown line " << line;
      }
      if (nCell != NP * NETA || nBend != 9 * NETA || nTw != 9 || nPair != NP || seen.size() != sc.size()) throw cms::Exception("MuhltType2") << "table file incomplete " << name;
    }
  };

  // segment as in light_sa.py segments(): global position and direction from the chamber frame, b, t and their errors
  struct SSeg { double phi, eta, b, t, eb, ep; int st, sid; bool hz; int idx; };  // idx: index in seg_ of MuhltPromptMuons
  constexpr int SID[9] = {0, 1, 2, 3, 5, 5, 6, 7, 8};

  struct Pair { int i, j, P, e; double eta, k, sk, chi2; };

  // curvature(): k = q/pT, expected error and chi2, 4 fixed iterations, the 5th gives chi2 and the error
  inline void curvature(const double y[3], const double D[3], const Tables& T, int p, int e, double& k, double& sk, double& chi2) {
    k = 0; double u = 0.15, I = 1;
    for (int it = 0; it < 5; ++it) {
      double C[3][3];
      for (int a = 0; a < 3; ++a) for (int b = 0; b < 3; ++b) C[a][b] = (a == b ? D[a] : 0.) + T.C1[p][e][a][b] * u * u;
      const double det = C[0][0] * (C[1][1] * C[2][2] - C[1][2] * C[2][1]) - C[0][1] * (C[1][0] * C[2][2] - C[1][2] * C[2][0]) + C[0][2] * (C[1][0] * C[2][1] - C[1][1] * C[2][0]);
      double Wm[3][3];
      Wm[0][0] = (C[1][1] * C[2][2] - C[1][2] * C[2][1]) / det; Wm[0][1] = (C[0][2] * C[2][1] - C[0][1] * C[2][2]) / det; Wm[0][2] = (C[0][1] * C[1][2] - C[0][2] * C[1][1]) / det;
      Wm[1][0] = (C[1][2] * C[2][0] - C[1][0] * C[2][2]) / det; Wm[1][1] = (C[0][0] * C[2][2] - C[0][2] * C[2][0]) / det; Wm[1][2] = (C[0][2] * C[1][0] - C[0][0] * C[1][2]) / det;
      Wm[2][0] = (C[1][0] * C[2][1] - C[1][1] * C[2][0]) / det; Wm[2][1] = (C[0][1] * C[2][0] - C[0][0] * C[2][1]) / det; Wm[2][2] = (C[0][0] * C[1][1] - C[0][1] * C[1][0]) / det;
      const double ak = std::abs(k); double r[3], J[3];
      for (int m = 0; m < 3; ++m) {
        const double* a = T.A[p][e][m];
        r[m] = y[m] - (a[0] * k + a[1] * k * ak + a[2] * k * k * k); J[m] = a[0] + 2 * a[1] * ak + 3 * a[2] * k * k;
      }
      double JW[3] = {0, 0, 0}; chi2 = 0;
      for (int b = 0; b < 3; ++b) for (int a = 0; a < 3; ++a) JW[b] += J[a] * Wm[a][b];
      I = JW[0] * J[0] + JW[1] * J[1] + JW[2] * J[2];
      for (int a = 0; a < 3; ++a) for (int b = 0; b < 3; ++b) chi2 += r[a] * Wm[a][b] * r[b];
      if (it < 4) { k = std::clamp(k + (JW[0] * r[0] + JW[1] * r[1] + JW[2] * r[2]) / I, -0.5, 0.5); u = std::abs(k); }
    }
    sk = 1 / std::sqrt(I);
  }

  // standalone candidate of sa.py build(group='support') with the columns of light_sa.build, plus its segments
  struct Cand { double k, sk, chi2, eta, phi0, phiIn; int nst, nseg, s, sj; std::vector<int> segs; int minSeg; };

  inline std::vector<Cand> build(const std::vector<SSeg>& S, const Tables& T) {
    // good_pairs(): all pairs in two stations of an allowed type, inside the windows, chi2 cut, pair type in use
    std::vector<Pair> P;
    for (size_t x = 0; x < S.size(); ++x)
      for (size_t z = 0; z < S.size(); ++z) {
        const SSeg &a = S[x], &b = S[z];
        if (!(a.st < b.st)) continue;
        const int p = T.pid[a.st][b.st]; if (p < 0) continue;
        const double eta = (a.hz || !b.hz) ? a.eta : b.eta; const int e = cell(eta); const bool both = a.hz && b.hz;
        const double y[3] = {a.b, b.b, wrap(b.phi - a.phi)};
        const double w[6] = {y[0], y[1], y[2], both ? b.eta - a.eta : 0., a.hz ? a.t : 0., b.hz ? b.t : 0.};
        bool in = std::isfinite(T.A[p][e][0][0]);
        for (int m = 0; m < 6 && in; ++m) in = std::abs(w[m]) <= T.W[p][e][m];
        if (!in) continue;
        const double D[3] = {a.eb * a.eb + T.floor[0] * T.floor[0], b.eb * b.eb + T.floor[1] * T.floor[1], std::pow(std::hypot(a.ep, b.ep), 2) + T.floor[2] * T.floor[2]};
        double k, sk, c; curvature(y, D, T, p, e, k, sk, c);
        if (!(c < ((std::abs(k) > T.chi2[2] && e < int(T.chi2[3])) ? T.chi2[1] : T.chi2[0]) && T.use[p])) continue;
        P.push_back({int(x), int(z), p, e, eta, k, sk, c});
      }
    std::vector<Cand> out;
    if (P.empty()) return out;
    // support: stations (merged ME1/1 and ME1) of segments that pass as a pair with both segments of the pair
    std::vector<std::map<int, int>> N(S.size());
    for (size_t q = 0; q < P.size(); ++q) { N[P[q].i][P[q].j] = q; N[P[q].j][P[q].i] = q; }
    std::vector<int> sup(P.size());
    for (size_t q = 0; q < P.size(); ++q) {
      std::set<int> st; const int a = P[q].i, b = P[q].j;
      for (const auto& [l, r] : N[a]) if (N[b].count(l) && S[l].sid != S[a].sid && S[l].sid != S[b].sid) st.insert(S[l].sid);
      sup[q] = st.size();
    }
    // connected components of the pairs; scipy labels components in the order of their smallest segment
    std::vector<int> par(S.size()); std::iota(par.begin(), par.end(), 0);
    std::function<int(int)> root = [&](int x) { while (par[x] != x) x = par[x] = par[par[x]]; return x; };
    for (const auto& q : P) { int a = root(q.i), b = root(q.j); if (a != b) par[std::max(a, b)] = std::min(a, b); }
    std::map<int, std::vector<int>> comp;  // root (= smallest segment of the component) -> pairs
    for (size_t q = 0; q < P.size(); ++q) comp[root(P[q].i)].push_back(q);
    for (auto& [r, qs] : comp) {
      int b = qs[0];
      for (int q : qs) if (sup[q] > sup[b] || (sup[q] == sup[b] && P[q].sk < P[b].sk)) b = q;  // lexsort((sk, -sup, label)), stable
      std::set<int> sg, sids; for (int q : qs) { sg.insert(P[q].i); sg.insert(P[q].j); }
      for (int s : sg) sids.insert(S[s].sid);
      const Pair& p = P[b]; const SSeg& a = S[p.i];
      const double bend = (p.k > 0 ? 1 : p.k < 0 ? -1 : 0) * cubic(T.g[a.st][cell(p.eta)], std::abs(p.k));
      Cand c{p.k, p.sk, p.chi2, p.eta, wrap(a.phi - bend), a.phi, int(sids.size()), int(sg.size()), a.st, S[p.j].st, {}, r};
      for (int s : sg) c.segs.push_back(S[s].idx);
      out.push_back(c);
    }
    return out;
  }
}  // namespace muhlt2
