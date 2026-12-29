"""Bộ máy phân tích thống kê XSMB: tần suất, lô gan, kiểm định ngẫu nhiên, bạc nhớ,
backtest chiến lược (không nhìn trước tương lai), walk-forward và mô phỏng Monte Carlo."""
from __future__ import annotations

import datetime as dt
import threading

import numpy as np
import pandas as pd
from scipy import stats

from data import COLS

P_PRIZE = 0.01                    # xác suất 1 giải có 2 số cuối trùng 1 số cho trước
N_PRIZE = 27
P_LO = 1 - (1 - P_PRIZE) ** N_PRIZE   # ~23.77%: xác suất 1 số lô về ít nhất 1 nháy / ngày
E_LO = N_PRIZE * P_PRIZE              # 0.27 nháy kỳ vọng / số / ngày
P_DE = 0.01
WEEKDAYS = ["Thứ 2", "Thứ 3", "Thứ 4", "Thứ 5", "Thứ 6", "Thứ 7", "Chủ nhật"]
PRIZE_GROUPS = [("ĐB", 0, 1), ("G1", 1, 2), ("G2", 2, 4), ("G3", 4, 10), ("G4", 10, 14),
                ("G5", 14, 20), ("G6", 20, 23), ("G7", 23, 27)]

STRATEGIES = {
    "hot": {"name": "Lô về nhiều (nóng)", "desc": "Chọn các số về nhiều nhất trong N ngày gần nhất", "useN": True},
    "cold": {"name": "Lô về ít (lạnh)", "desc": "Chọn các số về ít nhất trong N ngày gần nhất", "useN": True},
    "gan": {"name": "Lô gan", "desc": "Chọn các số lâu ngày chưa về nhất (gan dài nhất)", "useN": False},
    "roi": {"name": "Lô rơi", "desc": "Chọn các số đã về hôm qua (kỳ vọng rơi lại)", "useN": False},
    "bacnho": {"name": "Bạc nhớ", "desc": "Học từ lịch sử: hôm qua về số X thì hôm nay hay về số Y nhất", "useN": False},
    "random": {"name": "Ngẫu nhiên (đối chứng)", "desc": "Chọn bừa bằng máy – thước đo để so sánh", "useN": False},
}


def _f(x, nd=4):
    return None if x is None or (isinstance(x, float) and np.isnan(x)) else round(float(x), nd)


class Engine:
    def __init__(self, df: pd.DataFrame):
        self.df = df.reset_index(drop=True)
        self.dates = self.df["date"].to_numpy()
        self.nums = self.df[COLS].to_numpy()
        D = len(self.df)
        self.D = D
        l2 = np.array([[int(x[-2:]) for x in row] for row in self.nums], dtype=np.int16)
        self.l2 = l2
        counts = np.zeros((D, 100), dtype=np.int16)
        np.add.at(counts, (np.repeat(np.arange(D), N_PRIZE), l2.ravel()), 1)
        self.counts = counts
        self.pres = counts > 0
        self.de = l2[:, 0].astype(int)
        de1 = np.zeros((D, 100), dtype=np.int16)
        de1[np.arange(D), self.de] = 1
        self.de1 = de1
        self.cum = np.vstack([np.zeros((1, 100), np.int32), np.cumsum(counts, 0, dtype=np.int32)])
        self.cum_de = np.vstack([np.zeros((1, 100), np.int32), np.cumsum(de1, 0, dtype=np.int32)])
        # vị trí xuất hiện gần nhất TRƯỚC ngày t (để tính gan không nhìn trước)
        self.ls_lo = np.full((D + 1, 100), -1, dtype=np.int32)
        self.ls_de = np.full((D + 1, 100), -1, dtype=np.int32)
        ls, lsd = np.full(100, -1, np.int32), np.full(100, -1, np.int32)
        for t in range(D):
            self.ls_lo[t], self.ls_de[t] = ls, lsd
            ls = ls.copy(); ls[self.pres[t]] = t
            lsd = lsd.copy(); lsd[self.de[t]] = t
        self.ls_lo[D], self.ls_de[D] = ls, lsd
        self.noise = np.random.default_rng(20261124).random((D + 1, 100)) * 1e-3
        self.version = f"{self.dates[-1]}:{D}"
        self._cache: dict = {}
        self._lock = threading.Lock()
        self._bacnho_scores: dict = {}

    # ------------------------------------------------------------------ helpers
    def start_idx(self, years: float) -> int:
        last = dt.date.fromisoformat(self.dates[-1])
        cutoff = (last - dt.timedelta(days=int(round(years * 365.25)))).isoformat()
        return int(np.searchsorted(self.dates, cutoff, side="right"))

    def cached(self, key, fn):
        with self._lock:
            if key in self._cache:
                return self._cache[key]
        val = fn()
        with self._lock:
            self._cache[key] = val
        return val

    def mkt(self, market):
        return (self.counts, self.cum, self.ls_lo) if market == "lo" else (self.de1, self.cum_de, self.ls_de)

    def day_info(self, t: int) -> dict:
        d = dt.date.fromisoformat(self.dates[t])
        prizes = [{"name": n, "nums": list(self.nums[t][a:b])} for n, a, b in PRIZE_GROUPS]
        lo = sorted(int(x) for x in self.l2[t])
        dau = {str(i): [f"{x:02d}" for x in lo if x // 10 == i] for i in range(10)}
        duoi = {str(i): [f"{x:02d}" for x in lo if x % 10 == i] for i in range(10)}
        return {"date": self.dates[t], "dmy": d.strftime("%d/%m/%Y"), "weekday": WEEKDAYS[d.weekday()],
                "prizes": prizes, "de": f"{self.de[t]:02d}", "lo": [f"{x:02d}" for x in lo],
                "dau": dau, "duoi": duoi}

    def next_draw_date(self) -> dt.date:
        last = dt.date.fromisoformat(self.dates[-1])
        today = dt.date.today()
        return today if last < today else last + dt.timedelta(days=1)

    # ------------------------------------------------------------------ overview
    def overview(self, years: float) -> dict:
        s0 = self.start_idx(years)
        T = self.D - s0
        obs = self.counts[s0:].sum(0)
        chi_lo = stats.chisquare(obs)
        obs_de = self.de1[s0:].sum(0)
        chi_de = stats.chisquare(obs_de)
        gan = self.D - 1 - self.ls_lo[self.D]
        top_gan = np.argsort(-gan)[:10]
        last30 = self.cum[self.D] - self.cum[max(self.D - 30, 0)]
        hot = np.argsort(-last30 - self.noise[0])[:10]
        heat = (last30).tolist()
        return {
            "window": {"from": self.dates[s0], "to": self.dates[-1], "days": T, "years": years},
            "total_days": self.D, "first_date": self.dates[0],
            "latest": self.day_info(self.D - 1),
            "next_draw": self._date_label(self.next_draw_date()),
            "prob": {"lo": P_LO, "lo_exp_hits": E_LO, "de": P_DE},
            "chi_lo": {"stat": _f(chi_lo.statistic, 2), "p": _f(chi_lo.pvalue), "df": 99},
            "chi_de": {"stat": _f(chi_de.statistic, 2), "p": _f(chi_de.pvalue), "df": 99},
            "top_gan": [{"n": f"{i:02d}", "gan": int(gan[i]), "p": _f((1 - P_LO) ** gan[i], 6)} for i in top_gan],
            "hot30": [{"n": f"{i:02d}", "c": int(last30[i])} for i in hot],
            "heat30": heat, "heat30_exp": E_LO * 30,
        }

    @staticmethod
    def _date_label(d: dt.date) -> dict:
        return {"date": d.isoformat(), "dmy": d.strftime("%d/%m/%Y"), "weekday": WEEKDAYS[d.weekday()]}

    def results(self, offset: int, limit: int) -> dict:
        end = self.D - offset
        start = max(end - limit, 0)
        return {"items": [self.day_info(t) for t in range(end - 1, start - 1, -1)],
                "has_more": start > 0, "total": self.D}

    def result_by_date(self, date: str):
        i = int(np.searchsorted(self.dates, date))
        if i < self.D and self.dates[i] == date:
            return self.day_info(i)
        return None

    # ------------------------------------------------------------------ statistics
    def frequency(self, years: float, period: int | None) -> dict:
        s0 = self.start_idx(years)
        T = self.D - s0 if not period else min(period, self.D)
        a = self.D - T
        lo = (self.cum[self.D] - self.cum[a]).astype(int)
        de = (self.cum_de[self.D] - self.cum_de[a]).astype(int)
        days_pres = self.pres[a:].sum(0)
        e_lo, sd_lo = N_PRIZE * T * P_PRIZE, np.sqrt(N_PRIZE * T * P_PRIZE * (1 - P_PRIZE))
        e_de, sd_de = T * P_DE, np.sqrt(T * P_DE * (1 - P_DE))
        z_lo = (lo - e_lo) / sd_lo
        z_de = (de - e_de) / sd_de
        dau = [int(lo[i * 10:(i + 1) * 10].sum()) for i in range(10)]
        duoi = [int(lo[i::10].sum()) for i in range(10)]
        dau_de = [int(de[i * 10:(i + 1) * 10].sum()) for i in range(10)]
        duoi_de = [int(de[i::10].sum()) for i in range(10)]
        chi = stats.chisquare(lo)
        chi_de = stats.chisquare(de)
        return {
            "period_days": T, "from": self.dates[a], "to": self.dates[-1],
            "lo": lo.tolist(), "lo_days": days_pres.tolist(), "de": de.tolist(),
            "z_lo": [round(float(x), 2) for x in z_lo], "z_de": [round(float(x), 2) for x in z_de],
            "exp_lo": e_lo, "sd_lo": float(sd_lo), "exp_de": e_de, "sd_de": float(sd_de),
            "dau": dau, "duoi": duoi, "dau_de": dau_de, "duoi_de": duoi_de, "exp_dau": e_lo * 10, "exp_dau_de": e_de * 10,
            "chi_lo": {"stat": _f(chi.statistic, 2), "p": _f(chi.pvalue)},
            "chi_de": {"stat": _f(chi_de.statistic, 2), "p": _f(chi_de.pvalue)},
            "n_out2_lo": int((np.abs(z_lo) > 2).sum()), "n_out2_de": int((np.abs(z_de) > 2).sum()),
        }

    def gan_table(self, years: float) -> dict:
        s0 = self.start_idx(years)
        out = []
        cur_lo = self.D - 1 - self.ls_lo[self.D]
        cur_de = self.D - 1 - self.ls_de[self.D]
        for n in range(100):
            idx = np.flatnonzero(self.pres[s0:, n]) + s0
            gaps = np.diff(np.concatenate([[s0 - 1], idx])) - 1 if len(idx) else np.array([self.D - s0])
            max_lo = int(max(gaps.max(), cur_lo[n])) if len(gaps) else int(cur_lo[n])
            idd = np.flatnonzero(self.de[s0:] == n) + s0
            gd = np.diff(np.concatenate([[s0 - 1], idd])) - 1 if len(idd) else np.array([self.D - s0])
            max_de = int(max(gd.max(), cur_de[n]))
            out.append({"n": f"{n:02d}", "gan": int(cur_lo[n]), "max": max_lo,
                        "p": _f((1 - P_LO) ** cur_lo[n], 6),
                        "gan_de": int(cur_de[n]), "max_de": max_de, "p_de": _f((1 - P_DE) ** cur_de[n], 6),
                        "last": self.dates[self.ls_lo[self.D][n]] if self.ls_lo[self.D][n] >= 0 else None,
                        "last_de": self.dates[self.ls_de[self.D][n]] if self.ls_de[self.D][n] >= 0 else None})
        # Kỳ vọng gan dài nhất trong 100 số qua T ngày (mô phỏng nhanh theo công thức)
        T = self.D - s0
        return {"items": out, "days": T,
                "theory": [{"g": g, "p": _f((1 - P_LO) ** g, 6)} for g in (5, 10, 15, 20, 25, 30, 40)],
                "theory_de": [{"g": g, "p": _f((1 - P_DE) ** g, 6)} for g in (50, 100, 200, 300, 500)]}

    def gaps(self, years: float) -> dict:
        s0 = self.start_idx(years)
        allg = []
        for n in range(100):
            idx = np.flatnonzero(self.pres[s0:, n])
            if len(idx) > 1:
                allg.append(np.diff(idx) - 1)
        g = np.concatenate(allg)
        p = self.pres[s0:].mean()
        maxb = 30
        obs = np.bincount(np.minimum(g, maxb), minlength=maxb + 1)
        k = np.arange(maxb + 1)
        prob = (1 - p) ** k * p
        prob[-1] = (1 - p) ** maxb
        exp = prob * len(g)
        chi = stats.chisquare(obs, exp * obs.sum() / exp.sum())
        # lô rơi: P(về hôm nay | về hôm qua)
        a, b = self.pres[s0:-1], self.pres[s0 + 1:]
        n_roi, k_roi = int(a.sum()), int((a & b).sum())
        bt = stats.binomtest(k_roi, n_roi, p)
        return {"obs": obs.tolist(), "exp": [round(float(x), 1) for x in exp], "n": int(len(g)),
                "mean_obs": _f(g.mean(), 3), "mean_exp": _f((1 - p) / p, 3), "p_emp": _f(p),
                "chi": {"stat": _f(chi.statistic, 2), "p": _f(chi.pvalue)},
                "roi": {"n": n_roi, "k": k_roi, "rate": _f(k_roi / n_roi), "base": _f(p), "p": _f(bt.pvalue)}}

    def bacnho(self, years: float) -> dict:
        s0 = max(self.start_idx(years), 1)
        X = self.pres[s0 - 1:-1].astype(np.int32)
        Y = self.pres[s0:].astype(np.int32)
        C = X.T @ Y
        n_i = X.sum(0)
        base = Y.mean(0)
        expv = np.outer(n_i, base)
        pv = stats.binom.sf(C - 1, n_i[:, None], base[None, :])
        z = (C - expv) / np.sqrt(expv * (1 - base[None, :]))
        m = 10000
        flat = np.argsort(-z.ravel())[:25]
        # kiểm chứng ngoài mẫu: tìm cặp mạnh nhất nửa đầu, đo lại ở nửa sau
        mid = s0 + (self.D - s0) // 2
        X1, Y1 = self.pres[s0 - 1:mid - 1].astype(np.int32), self.pres[s0:mid].astype(np.int32)
        X2, Y2 = self.pres[mid - 1:-1].astype(np.int32), self.pres[mid:].astype(np.int32)
        C1, C2 = X1.T @ Y1, X2.T @ Y2
        n1, n2 = X1.sum(0), X2.sum(0)
        r1 = C1 / np.maximum(n1[:, None], 1)
        r2 = C2 / np.maximum(n2[:, None], 1)
        z1 = (C1 - np.outer(n1, Y1.mean(0))) / np.sqrt(np.outer(n1, Y1.mean(0)) * (1 - Y1.mean(0)))
        top1 = np.argsort(-z1.ravel())[:20]
        oos = [{"x": f"{i // 100:02d}", "y": f"{i % 100:02d}", "rate1": _f(r1.flat[i]), "rate2": _f(r2.flat[i]),
                "n2": int(n2[i // 100])} for i in top1]
        avg2 = float(np.mean([r2.flat[i] for i in top1]))
        return {
            "days": int(self.D - s0), "base": _f(base.mean()),
            "n_pairs": m, "sig_raw": int((pv < 0.05).sum()), "sig_expected": int(m * 0.05),
            "sig_bonf": int((pv * m < 0.05).sum()),
            "top": [{"x": f"{i // 100:02d}", "y": f"{i % 100:02d}", "n": int(n_i[i // 100]), "k": int(C.flat[i]),
                     "rate": _f(C.flat[i] / n_i[i // 100]), "base": _f(base[i % 100]), "z": _f(z.flat[i], 2),
                     "p": _f(pv.flat[i], 6), "p_adj": _f(min(1.0, pv.flat[i] * m), 4)} for i in flat],
            "oos": oos, "oos_avg_rate2": _f(avg2), "oos_base2": _f(Y2.mean()),
        }

    # ------------------------------------------------------------------ strategies
    def _bacnho_all(self, market: str) -> np.ndarray:
        """Điểm bạc nhớ cho mọi ngày t (chỉ dùng dữ liệu < t). Mảng (D+1,100)."""
        if market in self._bacnho_scores:
            return self._bacnho_scores[market]
        Y = self.pres if market == "lo" else self.de1.astype(bool)
        out = np.zeros((self.D + 1, 100))
        C = np.zeros((100, 100), np.float64)
        n = np.zeros(100)
        ysum = np.zeros(100)
        X = self.pres.astype(np.float64)
        Yf = Y.astype(np.float64)
        for t in range(2, self.D + 1):
            s = t - 1  # cặp (s-1 -> s) đã biết khi đứng ở ngày t
            C += np.outer(X[s - 1], Yf[s])
            n += X[s - 1]
            ysum += Yf[s]
            base = ysum / s
            sig = X[t - 1] > 0
            if sig.any():
                rate = C[sig].sum(0) / max(n[sig].sum(), 1)
                out[t] = rate / np.maximum(base, 1e-9)
        self._bacnho_scores[market] = out
        return out

    def scores(self, strat: str, market: str, N: int, ts: np.ndarray, fixed=None) -> np.ndarray:
        mat, cum, ls = self.mkt(market)
        nz = self.noise[ts]
        if strat == "hot":
            return (cum[ts] - cum[np.maximum(ts - N, 0)]) + nz
        if strat == "cold":
            return -(cum[ts] - cum[np.maximum(ts - N, 0)]) + nz
        if strat == "gan":
            return (ts[:, None] - 1 - ls[ts]) + nz
        if strat == "roi":
            if market == "lo":
                return self.counts[ts - 1].astype(float) + nz
            # đề: ưu tiên lô về hôm qua (đề "rơi" từ lô)
            return self.counts[ts - 1].astype(float) + self.de1[ts - 1] * 10 + nz
        if strat == "bacnho":
            return self._bacnho_all(market)[ts] + nz * 1e-3
        if strat == "fixed":
            base = np.zeros((len(ts), 100))
            for i, x in enumerate(fixed or []):
                base[:, int(x)] = 100 - i
            return base + nz
        return nz.copy()  # random

    def picks(self, strat, market, k, N, ts, fixed=None):
        sc = self.scores(strat, market, N, ts, fixed)
        return np.argsort(-sc, axis=1)[:, :k]

    def _evaluate(self, picks: np.ndarray, ts: np.ndarray, market: str, cfg: dict, curve=True) -> dict:
        k = picks.shape[1]
        if market == "lo":
            hits = np.take_along_axis(self.counts[ts], picks, 1).astype(np.int64)  # nháy
            pres = hits > 0
            stake = cfg["lo_points"]
            cost_d = np.full(len(ts), k * stake * cfg["lo_price"], dtype=np.float64)
            win_d = hits.sum(1) * stake * cfg["lo_payout"]
            p0 = P_LO
        else:
            pres = picks == self.de[ts][:, None]
            hits = pres.astype(np.int64)
            stake = cfg["de_stake"]
            cost_d = np.full(len(ts), k * stake, dtype=np.float64)
            win_d = hits.sum(1) * stake * cfg["de_rate"]
            p0 = P_DE
        profit_d = win_d - cost_d
        eq = np.cumsum(profit_d)
        n_trials = pres.size
        n_succ = int(pres.sum())
        bt = stats.binomtest(n_succ, n_trials, p0)
        day_hit = pres.any(1)
        # chuỗi ngày trượt dài nhất
        longest = cur = 0
        for h in day_hit:
            cur = 0 if h else cur + 1
            longest = max(longest, cur)
        peak = np.maximum.accumulate(np.concatenate([[0], eq]))
        mdd = float((peak[1:] - eq).max()) if len(eq) else 0.0
        cost, win = float(cost_d.sum()), float(win_d.sum())
        res = {"days": int(len(ts)), "trials": n_trials, "success": n_succ, "rate": _f(n_succ / n_trials),
               "rate_theory": _f(p0), "p_value": _f(bt.pvalue), "day_hit_rate": _f(day_hit.mean()),
               "nhay": int(hits.sum()), "cost": cost, "win": win, "profit": win - cost,
               "roi": _f((win - cost) / cost if cost else 0), "max_dd": mdd, "longest_miss": int(longest)}
        if curve:
            step = max(1, len(eq) // 300)
            sel = np.arange(0, len(eq), step)
            if sel[-1] != len(eq) - 1:
                sel = np.append(sel, len(eq) - 1)
            res["curve"] = {"x": [self.dates[ts[i]] for i in sel], "y": [round(float(eq[i])) for i in sel]}
        return res

    def backtest(self, strat, market, k, N, years, cfg, fixed=None, curve=True, ts=None):
        if ts is None:
            s0 = max(self.start_idx(years), 2)
            ts = np.arange(s0, self.D)
        P = self.picks(strat, market, k, N, ts, fixed)
        r = self._evaluate(P, ts, market, cfg, curve)
        r.update(strategy=strat, name=STRATEGIES.get(strat, {"name": "Số cố định"})["name"], N=N, k=k, market=market)
        return r

    def random_band(self, market, k, years, cfg, runs=300):
        key = ("band", self.version, market, k, years, tuple(sorted(cfg.items())), runs)

        def calc():
            s0 = max(self.start_idx(years), 2)
            ts = np.arange(s0, self.D)
            rng = np.random.default_rng(7)
            eqs, rois, rates = [], [], []
            for _ in range(runs):
                P = np.argpartition(rng.random((len(ts), 100)), k, axis=1)[:, :k]
                r = self._evaluate(P, ts, market, cfg, curve=False)
                rois.append(r["roi"]); rates.append(r["rate"])
                if market == "lo":
                    hits = np.take_along_axis(self.counts[ts], P, 1).sum(1)
                    prof = hits * cfg["lo_points"] * cfg["lo_payout"] - k * cfg["lo_points"] * cfg["lo_price"]
                else:
                    hits = (P == self.de[ts][:, None]).sum(1)
                    prof = hits * cfg["de_stake"] * cfg["de_rate"] - k * cfg["de_stake"]
                eqs.append(np.cumsum(prof))
            E = np.array(eqs)
            step = max(1, len(ts) // 300)
            sel = np.arange(0, len(ts), step)
            if sel[-1] != len(ts) - 1:
                sel = np.append(sel, len(ts) - 1)
            q = np.percentile(E[:, sel], [2.5, 50, 97.5], axis=0)
            return {"runs": runs, "roi_lo": _f(np.percentile(rois, 2.5)), "roi_med": _f(np.median(rois)),
                    "roi_hi": _f(np.percentile(rois, 97.5)), "rate_lo": _f(np.percentile(rates, 2.5)),
                    "rate_hi": _f(np.percentile(rates, 97.5)),
                    "x": [self.dates[ts[i]] for i in sel], "q_lo": q[0].round().tolist(),
                    "q_med": q[1].round().tolist(), "q_hi": q[2].round().tolist()}
        return self.cached(key, calc)

    def compare(self, market, k, N, years, cfg, fixed=None):
        key = ("cmp", self.version, market, k, N, years, tuple(sorted(cfg.items())), tuple(fixed or []))

        def calc():
            rows = [self.backtest(s, market, k, N, years, cfg) for s in STRATEGIES]
            if fixed:
                rows.append(self.backtest("fixed", market, len(fixed), N, years, cfg, fixed))
            band = self.random_band(market, k, years, cfg)
            for r in rows:
                r["in_band"] = band["roi_lo"] <= r["roi"] <= band["roi_hi"] if r["k"] == k else None
            ev = (E_LO * cfg["lo_payout"] / cfg["lo_price"] - 1) if market == "lo" else (P_DE * cfg["de_rate"] - 1)
            return {"rows": rows, "band": band, "ev_theory": _f(ev)}
        return self.cached(key, calc)

    def walk_forward(self, market, k, years, cfg):
        key = ("wf", self.version, market, k, years, tuple(sorted(cfg.items())))

        def calc():
            s0 = max(self.start_idx(years), 2)
            mid = s0 + (self.D - s0) // 2
            ts1, ts2 = np.arange(s0, mid), np.arange(mid, self.D)
            combos = []
            for s, meta in STRATEGIES.items():
                if s == "random":
                    continue
                for N in ([3, 7, 14, 30, 60, 100, 200] if meta["useN"] else [0]):
                    r1 = self.backtest(s, market, k, N, years, cfg, curve=False, ts=ts1)
                    r2 = self.backtest(s, market, k, N, years, cfg, curve=False, ts=ts2)
                    combos.append({"strategy": s, "name": meta["name"], "N": N, "roi_in": r1["roi"], "roi_out": r2["roi"],
                                   "rate_in": r1["rate"], "rate_out": r2["rate"]})
            best = max(combos, key=lambda c: c["roi_in"])
            ri = np.array([c["roi_in"] for c in combos]); ro = np.array([c["roi_out"] for c in combos])
            corr = float(np.corrcoef(ri, ro)[0, 1]) if len(combos) > 2 else 0.0
            return {"in_from": self.dates[s0], "in_to": self.dates[mid - 1], "out_from": self.dates[mid], "out_to": self.dates[-1],
                    "combos": sorted(combos, key=lambda c: -c["roi_in"]), "best": best, "corr": _f(corr, 3)}
        return self.cached(key, calc)

    # ------------------------------------------------------------------ today
    def today(self, years, k_lo, k_de, N, cfg):
        ts = np.array([self.D])
        cmp_lo = self.compare("lo", k_lo, N, years, cfg)
        cmp_de = self.compare("de", k_de, N, years, cfg)
        by_lo = {r["strategy"]: r for r in cmp_lo["rows"]}
        by_de = {r["strategy"]: r for r in cmp_de["rows"]}
        cards, votes = [], np.zeros(100, int)
        for s, meta in STRATEGIES.items():
            pl = self.picks(s, "lo", k_lo, N, ts)[0]
            pd_ = self.picks(s, "de", k_de, N, ts)[0]
            if s != "random":
                votes[pl] += 1
            bl, bd = by_lo[s], by_de[s]
            cards.append({"strategy": s, "name": meta["name"], "desc": meta["desc"].replace("N ngày", f"{N} ngày"),
                          "lo": [f"{x:02d}" for x in pl], "de": [f"{x:02d}" for x in pd_],
                          "bt_lo": {k_: bl[k_] for k_ in ("rate", "roi", "p_value", "in_band", "days", "longest_miss")},
                          "bt_de": {k_: bd[k_] for k_ in ("rate", "roi", "p_value", "in_band", "days", "longest_miss")}})
        cons = [{"n": f"{i:02d}", "votes": int(votes[i])} for i in np.argsort(-votes - self.noise[0]) if votes[i] >= 2]
        gan = self.D - 1 - self.ls_lo[self.D]
        return {"target": self._date_label(self.next_draw_date()), "data_to": self.dates[-1],
                "cards": cards, "consensus": cons,
                "prob": {"lo": P_LO, "de": P_DE, "lo_k": 1 - (1 - P_PRIZE * k_lo) ** N_PRIZE, "de_k": P_DE * k_de},
                "ev": {"lo": cmp_lo["ev_theory"], "de": cmp_de["ev_theory"]},
                "band_lo": {k_: cmp_lo["band"][k_] for k_ in ("roi_lo", "roi_hi")},
                "band_de": {k_: cmp_de["band"][k_] for k_ in ("roi_lo", "roi_hi")},
                "max_gan": int(gan.max())}

    # ------------------------------------------------------------------ number detail
    def number(self, n: int, years: float) -> dict:
        s0 = self.start_idx(years)
        T = self.D - s0
        col = self.counts[:, n]
        idx = np.flatnonzero(col[s0:] > 0) + s0
        gaps = np.diff(idx) - 1 if len(idx) > 1 else np.array([], int)
        cur = int(self.D - 1 - self.ls_lo[self.D][n])
        cur_de = int(self.D - 1 - self.ls_de[self.D][n])
        years_list = sorted({d[:4] for d in self.dates[s0:]})
        yearly = [{"y": y, "c": int(col[(np.char.startswith(self.dates.astype(str), y))].sum())} for y in years_list]
        last60 = [{"d": self.dates[t], "c": int(col[t]), "de": bool(self.de[t] == n)} for t in range(max(self.D - 60, 0), self.D)]
        recent = []
        for t in idx[::-1][:15]:
            where = [name for name, a, b in PRIZE_GROUPS for j in range(a, b) if self.l2[t][j] == n]
            recent.append({"d": self.dates[t], "dmy": dt.date.fromisoformat(self.dates[t]).strftime("%d/%m/%Y"),
                           "c": int(col[t]), "where": where})
        # bạc nhớ: hôm nay về n -> ngày mai?
        s1 = max(s0, 1)
        X = self.pres[s1 - 1:-1, n]
        Y = self.pres[s1:]
        nx = int(X.sum())
        cnt = Y[X].sum(0)
        base = Y.mean(0)
        pv = stats.binom.sf(cnt - 1, max(nx, 1), base)
        top = np.argsort(pv)[:6]
        follow = [{"y": f"{j:02d}", "rate": _f(cnt[j] / max(nx, 1)), "base": _f(base[j]), "p": _f(pv[j], 5),
                   "p_adj": _f(min(1, pv[j] * 100), 4)} for j in top]
        de_dates = [self.dates[t] for t in np.flatnonzero(self.de[s0:] == n)[::-1][:10] + s0]
        hist = np.bincount(np.minimum(gaps, 20), minlength=21).tolist() if len(gaps) else [0] * 21
        return {"n": f"{n:02d}", "days": T, "nhay": int(col[s0:].sum()), "days_present": int(len(idx)),
                "exp_nhay": E_LO * T, "exp_days": P_LO * T, "rate": _f(len(idx) / T if T else 0),
                "gan": cur, "max_gan": int(max(gaps.max() if len(gaps) else 0, cur)), "p_gan": _f((1 - P_LO) ** cur, 6),
                "gan_de": cur_de, "de_count": int((self.de[s0:] == n).sum()), "de_exp": T * P_DE, "de_dates": de_dates,
                "yearly": yearly, "last60": last60, "recent": recent, "follow": follow, "follow_n": nx,
                "gap_hist": hist, "gap_mean": _f(gaps.mean() if len(gaps) else 0, 2), "gap_mean_exp": _f((1 - P_LO) / P_LO, 2)}

    # ------------------------------------------------------------------ Monte Carlo
    @staticmethod
    def simulate(market, k, days, cfg, bankroll=0, runs=5000, seed=None):
        rng = np.random.default_rng(seed)
        if market == "lo":
            hits = rng.binomial(N_PRIZE, k / 100, size=(runs, days))
            prof = hits * cfg["lo_points"] * cfg["lo_payout"] - k * cfg["lo_points"] * cfg["lo_price"]
            stake_day = k * cfg["lo_points"] * cfg["lo_price"]
        else:
            hits = rng.random((runs, days)) < k / 100
            prof = hits * cfg["de_stake"] * cfg["de_rate"] - k * cfg["de_stake"]
            stake_day = k * cfg["de_stake"]
        eq = np.cumsum(prof, axis=1, dtype=np.float64)
        step = max(1, days // 200)
        sel = np.arange(step - 1, days, step)
        if sel[-1] != days - 1:
            sel = np.append(sel, days - 1)
        q = np.percentile(eq[:, sel], [5, 25, 50, 75, 95], axis=0)
        final = eq[:, -1]
        hist, edges = np.histogram(final, bins=40)
        ruin = float((eq.min(1) <= -bankroll).mean()) if bankroll > 0 else None
        return {"days": days, "runs": runs, "stake_day": stake_day, "total_stake": stake_day * days,
                "x": (sel + 1).tolist(), "q": [r.round().tolist() for r in q],
                "p_profit": _f((final > 0).mean()), "mean": float(final.mean()), "median": float(np.median(final)),
                "p5": float(np.percentile(final, 5)), "p95": float(np.percentile(final, 95)),
                "best": float(final.max()), "worst": float(final.min()),
                "hist": hist.tolist(), "edges": [round(float(e)) for e in edges], "ruin": _f(ruin) if ruin is not None else None,
                "ev_day": float(prof.mean())}
