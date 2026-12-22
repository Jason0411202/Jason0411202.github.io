## 外積、線段相交與點在多邊形內
`cross(a, b, c)` 是向量 ab 與 ac 的外積，正代表 c 在 a 朝 b 方向的左側，負代表右側，0 代表三點共線，座標的絕對值不超過 10^9 時結果不會超出 `llt` 的範圍。
`onSegment(a, b, p)` 判斷 p 是否在線段 ab 上，`segIntersect` 判斷兩條線段是否有公共點，兩者都是 O(1)。
`locate(poly, p)` 以射線法判斷 p 與簡單多邊形的位置關係，回傳 0 代表外部、1 代表內部、2 代表邊界，時間複雜度 O(n)，n 是頂點數。
```cpp
struct Point {
    llt x, y;
};

// 向量 ab 與 ac 的外積，正代表 c 在 a 朝 b 的左側，負代表右側，0 代表三點共線
llt cross(Point a, Point b, Point c) {
    return (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x);
}

// 外積的正負號，以 1、-1、0 表示
int sgn(llt v) {
    if (v > 0) return 1;
    if (v < 0) return -1;
    return 0;
}

// p 是否在線段 ab 上，需要三點共線且座標落在兩端點之間
bool onSegment(Point a, Point b, Point p) {
    if (cross(a, b, p) != 0) return false;
    bool inX = min(a.x, b.x) <= p.x && p.x <= max(a.x, b.x);
    bool inY = min(a.y, b.y) <= p.y && p.y <= max(a.y, b.y);
    return inX && inY;
}

// 線段 p1p2 與 p3p4 是否有公共點
bool segIntersect(Point p1, Point p2, Point p3, Point p4) {
    llt d1 = cross(p1, p2, p3), d2 = cross(p1, p2, p4);
    llt d3 = cross(p3, p4, p1), d4 = cross(p3, p4, p2);
    // 四點共線時，有端點落在另一條線段上才相交
    if (d1 == 0 && d2 == 0) {
        return onSegment(p1, p2, p3) || onSegment(p1, p2, p4) || onSegment(p3, p4, p1) || onSegment(p3, p4, p2);
    }
    // 兩組端點都不嚴格位於另一條直線的同一側才相交
    return sgn(d1) * sgn(d2) <= 0 && sgn(d3) * sgn(d4) <= 0;  // 外積直接相乘會溢位，只乘正負號
}

// 射線法，回傳 0 代表 p 在多邊形外部，1 代表內部，2 代表邊界
int locate(const vector<Point>& poly, Point p) {
    int n = poly.size();
    int counter = 0;  // 向右的射線穿過的邊數
    for (int i = 0; i < n; i++) {
        Point a = poly[i], b = poly[(i + 1) % n];
        if (onSegment(a, b, p)) return 2;
        // 交換端點使 a 為 y 座標較小的一端
        if (a.y > b.y) swap(a, b);
        // 邊跨過 p 所在的水平線，下端點算、上端點不算，且邊位於 p 的右方
        if (a.y <= p.y && p.y < b.y && cross(a, b, p) > 0) counter++;
    }
    // 穿過奇數次在內部，偶數次在外部
    return counter % 2;
}
```

## 鞋帶公式與 Pick 定理
多邊形的頂點依序存在 `x`、`y`，順時針或逆時針皆可，`area2` 以鞋帶公式回傳面積的兩倍 2A，時間複雜度 O(n)。
`latticePoints` 回傳內部格點數 I 與邊界格點數 B，每條邊不含終點的格點數是 gcd(|dx|, |dy|)，再由 Pick 定理 A = I + B/2 - 1 算出 I，時間複雜度 O(n log C)，C 是座標差的最大值。
座標的絕對值不超過 10^9 時 2A 不超過 8·10^18，但累加途中的部分和可能超過 `llt`，因此以 `__int128` 累加。
```cpp
// 鞋帶公式，回傳多邊形面積的兩倍
llt area2(const vector<llt>& x, const vector<llt>& y) {
    int n = x.size();
    __int128 sum = 0;  // 最終結果在 llt 範圍內，但累加途中的部分和可能超過 llt
    for (int i = 0; i < n; i++) {
        int j = (i + 1) % n;  // 最後一個頂點的下一個是第一個頂點
        sum += x[i] * y[j] - x[j] * y[i];  // 每一項最大 2·10^18，先以 llt 算出再累加
    }
    // 頂點順時針排列時總和為負，取絕對值
    if (sum < 0) sum = -sum;
    return (llt)sum;
}

// Pick 定理，回傳 {內部格點數 I, 邊界格點數 B}，頂點必須是格點
pair<llt, llt> latticePoints(const vector<llt>& x, const vector<llt>& y) {
    int n = x.size();
    llt boundary = 0;
    for (int i = 0; i < n; i++) {
        int j = (i + 1) % n;
        // 這條邊上不含終點的格點數是 gcd(|dx|, |dy|)
        boundary += __gcd(abs(x[j] - x[i]), abs(y[j] - y[i]));
    }
    // A = I + B/2 - 1 移項得 I = (2A - B + 2) / 2
    llt inside = (area2(x, y) - boundary + 2) / 2;
    return {inside, boundary};
}
```

## 凸包：Andrew 單調鏈
`convexHull(p)` 回傳凸包上的點，依逆時針順序排列，從 x 最小的點中 y 最小的那一個開始，時間複雜度 O(n log n)。
外積小於 0 才移除，落在凸包邊上的共線點也會保留，此時需要凸包面積為正，也就是點不能全部共線。
只需要凸包的頂點時，把移除條件改成外積小於等於 0。
```cpp
// 外積 (b - a) × (c - a)，正值代表 a → b → c 左轉，負值代表右轉，0 代表共線
llt cross(pair<llt, llt> a, pair<llt, llt> b, pair<llt, llt> c) {
    return (b.first - a.first) * (c.second - a.second) - (b.second - a.second) * (c.first - a.first);
}

// Andrew 單調鏈，回傳逆時針順序的凸包，保留邊上的共線點
vector<pair<llt, llt>> convexHull(vector<pair<llt, llt>> p) {
    // 依 x 由小到大排序，x 相同時依 y 由小到大
    sort(p.begin(), p.end());
    int n = p.size();
    vector<pair<llt, llt>> hull;
    // 第一輪由左往右建下凸包，第二輪把點反轉後由右往左建上凸包
    for (int pass = 0; pass < 2; pass++) {
        int start = hull.size();  // 這一輪的折線在 hull 中的起點
        for (int i = 0; i < n; i++) {
            // 最後兩點與 p[i] 形成右轉時，最後一點不在凸包上
            while ((int)hull.size() - start >= 2 && cross(hull[hull.size() - 2], hull.back(), p[i]) < 0) {
                hull.pop_back();
            }
            hull.push_back(p[i]);
        }
        hull.pop_back();  // 終點是另一段的起點，移除以免重複
        reverse(p.begin(), p.end());
    }
    return hull;
}
```

## 掃描線：水平與垂直線段的交點數
`countCrossings(hor, ver)` 回傳互相交叉的水平線段與垂直線段組數，水平線段寫成 {y, x1, x2}，垂直線段寫成 {x, y1, y2}，其中 x1 ≤ x2、y1 ≤ y2，端點相碰也算相交。
掃描線由左往右處理事件，同一個 x 依序處理加入、查詢、移除，BIT 記錄每個 y 座標上進行中的水平線段數量，y 座標先做座標壓縮。
時間複雜度 O(n log n)，n 是線段總數。
```cpp
vector<int> bit;  // BIT，索引從 1 開始

// 位置 k 加上 delta
void add(int k, int delta) {
    for (; k < (int)bit.size(); k += k & -k) bit[k] += delta;
}

// 位置 1 到 k 的總和
int sum(int k) {
    int res = 0;
    for (; k > 0; k -= k & -k) res += bit[k];
    return res;
}

// 水平線段 {y, x1, x2} 與垂直線段 {x, y1, y2} 互相交叉的組數
llt countCrossings(const vector<array<int, 3>>& hor, const vector<array<int, 3>>& ver) {
    // 水平線段的 y 座標壓縮成 1 到 m 的編號
    vector<int> ys;
    for (const auto& h : hor) ys.push_back(h[0]);
    sort(ys.begin(), ys.end());
    ys.erase(unique(ys.begin(), ys.end()), ys.end());
    // 事件 {x, type, lo, hi}，type 為 0 加入、1 查詢、2 移除，排序後同一個 x 依此順序處理
    vector<array<int, 4>> events;
    for (const auto& h : hor) {
        int k = lower_bound(ys.begin(), ys.end(), h[0]) - ys.begin() + 1;
        events.push_back({h[1], 0, k, k});
        events.push_back({h[2], 2, k, k});
    }
    for (const auto& v : ver) {
        // 編號落在 [lo, hi] 的 y 座標恰好是落在 [y1, y2] 內的 y 座標
        int lo = lower_bound(ys.begin(), ys.end(), v[1]) - ys.begin() + 1;
        int hi = upper_bound(ys.begin(), ys.end(), v[2]) - ys.begin();
        events.push_back({v[0], 1, lo, hi});
    }
    sort(events.begin(), events.end());
    bit.assign(ys.size() + 1, 0);
    llt ans = 0;  // 交點數可能超過 int
    for (const auto& e : events) {
        if (e[1] == 0) add(e[2], 1);
        else if (e[1] == 2) add(e[2], -1);
        else ans += sum(e[3]) - sum(e[2] - 1);
    }
    return ans;
}
```

## 最近點對
`closestPair(p)` 回傳最近點對距離的平方，點至少兩個且互不相同，時間複雜度 O(n log n)。
依 x 排序後由左往右掃描，`set` 以 (y, x) 存放 x 差不超過目前最小距離 d 的點，每個點只需檢查 y 差不超過 d 的常數個點。
座標的絕對值不超過 10^9 時距離平方最大約 8·10^18，仍在 `llt` 的範圍內。
```cpp
// 回傳最近點對距離的平方
llt closestPair(vector<pair<llt, llt>> p) {
    // 依 x 由小到大排序，由左往右掃描
    sort(p.begin(), p.end());
    set<pair<llt, llt>> active;  // x 差不超過 d 的點，存成 (y, x) 使其依 y 排序
    llt Min = LLONG_MAX;  // 目前最小距離的平方
    int l = 0;  // active 中最左邊的點在 p 中的索引
    for (int i = 0; i < (int)p.size(); i++) {
        llt d = (llt)sqrt((double)Min) + 1;  // 目前的最小距離，多加 1 避免浮點誤差
        // 移除 x 差超過 d 的點
        while (p[i].first - p[l].first > d) {
            active.erase({p[l].second, p[l].first});
            l++;
        }
        // 只檢查 y 座標落在 [y - d, y + d] 內的點
        auto it = active.lower_bound({p[i].second - d, LLONG_MIN});
        while (it != active.end() && it->first <= p[i].second + d) {
            llt dx = p[i].first - it->second, dy = p[i].second - it->first;
            Min = min(Min, dx * dx + dy * dy);
            it++;
        }
        active.insert({p[i].second, p[i].first});
    }
    return Min;
}
```

## 掃描線：矩形聯集面積
`unionArea(rects)` 回傳矩形聯集的面積，矩形寫成 {x1, y1, x2, y2}，代表左下角 (x1, y1) 與右上角 (x2, y2)，需要 x1 < x2 且 y1 < y2。
線段樹的葉節點是座標壓縮後相鄰兩個 y 座標之間的單位區間，`counter` 記錄完整覆蓋節點的矩形數，`len` 記錄節點區間內被覆蓋的長度。
時間複雜度 O(n log n)，只查詢根節點的 `len[1]`，因此不需要懶標記。
```cpp
vector<int> ys;  // 排序去重後的 y 座標，單位區間 i 是 ys[i] 到 ys[i+1]
vector<int> counter;  // counter[v] 是停在節點 v、完整覆蓋其區間的矩形數
vector<int> len;  // len[v] 是節點 v 的區間內被覆蓋的長度

// 單位區間 [ql, qr] 的覆蓋次數加上 d，節點 v 負責單位區間 [l, r]
void update(int v, int l, int r, int ql, int qr, int d) {
    if (ql <= l && r <= qr) {
        counter[v] += d;
    } else {
        // 只往與 [ql, qr] 有交集的子節點遞迴
        int m = (l + r) / 2;
        if (ql <= m) update(2 * v, l, m, ql, qr, d);
        if (qr > m) update(2 * v + 1, m + 1, r, ql, qr, d);
    }
    // 有矩形完整覆蓋時整段都算，否則由子節點合併
    if (counter[v] > 0) len[v] = ys[r + 1] - ys[l];
    else if (l == r) len[v] = 0;
    else len[v] = len[2 * v] + len[2 * v + 1];
}

// 矩形 {x1, y1, x2, y2} 的聯集面積
llt unionArea(const vector<array<int, 4>>& rects) {
    ys.clear();
    for (const auto& rc : rects) {
        ys.push_back(rc[1]);
        ys.push_back(rc[3]);
    }
    // 座標壓縮，相鄰兩個 y 座標之間是一個單位區間
    sort(ys.begin(), ys.end());
    ys.erase(unique(ys.begin(), ys.end()), ys.end());
    int k = ys.size() - 1;  // 單位區間的個數
    // 事件 {x, d, a, b}，在 x 把單位區間 a 到 b 的覆蓋次數加上 d
    vector<array<int, 4>> events;
    for (const auto& rc : rects) {
        int a = lower_bound(ys.begin(), ys.end(), rc[1]) - ys.begin();
        int b = lower_bound(ys.begin(), ys.end(), rc[3]) - ys.begin() - 1;
        events.push_back({rc[0], 1, a, b});
        events.push_back({rc[2], -1, a, b});
    }
    sort(events.begin(), events.end());
    counter.assign(4 * k, 0);
    len.assign(4 * k, 0);
    llt ans = 0;
    for (int i = 0; i < (int)events.size(); i++) {
        // 上一個事件到這個事件之間，被覆蓋的 y 長度固定是 len[1]
        if (i > 0) ans += 1LL * len[1] * (events[i][0] - events[i - 1][0]);
        update(1, 0, k - 1, events[i][2], events[i][3], events[i][1]);
    }
    return ans;
}
```

## 凸包優化：直線的上包絡線
`upperHull(lines)` 回傳直線 y = k·x + b 的上包絡線，由左到右依序是構成上包絡線的直線，斜率遞增，時間複雜度 O(n log n)。
`queryHull(hull, x)` 以二分搜找出所有直線在 x 的最大值，時間複雜度 O(log n)，查詢的 x 遞增時可以改用只往後移的指標。
至少需要一條直線，斜率與截距的絕對值不超過 10^9 時，`useless` 交叉相乘的結果不超過 4·10^18。
```cpp
// 直線 y = k·x + b
struct Line {
    llt k, b;
    llt eval(llt x) const {
        return k * x + b;
    }
};

// 斜率 l1.k < l2.k < l3.k 時，判斷 l2 是否永遠不會是最大值
bool useless(const Line& l1, const Line& l2, const Line& l3) {
    // l2 與 l3 的交點不在 l1 與 l2 的交點右邊，交叉相乘避免除法
    return (l2.b - l3.b) * (l2.k - l1.k) <= (l1.b - l2.b) * (l3.k - l2.k);
}

// 回傳上包絡線，由下到上是包絡線由左到右的各段
vector<Line> upperHull(vector<Line> lines) {
    // 依斜率由小到大排序，斜率相同時截距小的在前
    sort(lines.begin(), lines.end(), [](const Line& p, const Line& q) {
        if (p.k != q.k) return p.k < q.k;
        return p.b < q.b;
    });
    vector<Line> hull;
    for (const Line& l : lines) {
        // 斜率相同時截距較大的線處處較高，移除堆疊頂端
        if (!hull.empty() && hull.back().k == l.k) hull.pop_back();
        while (hull.size() >= 2 && useless(hull[hull.size() - 2], hull.back(), l)) hull.pop_back();
        hull.push_back(l);
    }
    return hull;
}

// 所有直線在 x 的最大值
llt queryHull(const vector<Line>& hull, llt x) {
    int lo = 0, hi = hull.size() - 1;
    // 二分搜最大值所在的直線，下一條線在 x 不低於目前的線時往右找
    while (lo < hi) {
        int mid = (lo + hi) / 2;
        if (hull[mid].eval(x) <= hull[mid + 1].eval(x)) lo = mid + 1;
        else hi = mid;
    }
    return hull[lo].eval(x);
}
```

## 李超線段樹
使用前以 `tree.assign(4 * (C + 1), Line{0, LLONG_MIN})` 建立位置 0 到 C 的樹，`insertLine(1, 0, C, line)` 加入整條直線，`insertSegment(1, 0, C, l, r, line)` 加入只在 [l, r] 有效的直線，`query(1, 0, C, x)` 查詢位置 x 的最大值。
加入直線與查詢都是 O(log C)，加入線段是 O(log^2 C)，查詢結果為 `LLONG_MIN` 代表位置 x 沒有任何有效的直線。
求最小值時把每條直線的 k 與 b 取負號後加入，查詢結果不是 `LLONG_MIN` 時再取負號即為答案。
```cpp
// 直線 y = k·x + b
struct Line {
    llt k, b;
    llt eval(llt x) const {
        return k * x + b;
    }
};

vector<Line> tree;  // tree[v] 是節點 v 保留的直線，也就是在節點區間中點較高的那條

// 把直線 nw 放進節點 v 的子樹，節點 v 負責位置 [l, r]
void insertLine(int v, int l, int r, Line nw) {
    int m = (l + r) / 2;
    // 在中點較高的直線留在節點，nw 換成中點較低的那條
    if (nw.eval(m) > tree[v].eval(m)) swap(tree[v], nw);
    if (l == r) return;
    // 中點較低的直線只可能在一端較高，往那一側處理，兩端都不較高就捨棄
    if (nw.eval(l) > tree[v].eval(l)) insertLine(2 * v, l, m, nw);
    else if (nw.eval(r) > tree[v].eval(r)) insertLine(2 * v + 1, m + 1, r, nw);
}

// 只在 [ql, qr] 有效的直線，拆成完全落在 [ql, qr] 內的節點再各自插入
void insertSegment(int v, int l, int r, int ql, int qr, Line nw) {
    if (qr < l || r < ql) return;
    if (ql <= l && r <= qr) {
        insertLine(v, l, r, nw);
        return;
    }
    int m = (l + r) / 2;
    insertSegment(2 * v, l, m, ql, qr, nw);
    insertSegment(2 * v + 1, m + 1, r, ql, qr, nw);
}

// 從根走到位置 x 的葉節點，沿路取各節點直線在 x 的最大值
llt query(int v, int l, int r, int x) {
    llt res = tree[v].eval(x);
    if (l == r) return res;
    int m = (l + r) / 2;
    if (x <= m) return max(res, query(2 * v, l, m, x));
    return max(res, query(2 * v + 1, m + 1, r, x));
}
```
