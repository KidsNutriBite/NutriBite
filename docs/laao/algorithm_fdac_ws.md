# FDAC-WS: Feedback-Driven Adaptive Concurrency and Workload Scheduling

## 1. Problem Statement
Static concurrency limits for heterogeneous AI workloads (NER, RAG, Food Recognition) either under-utilize hardware during normal load or cause queue saturation, tail-latency spikes, and OOM/timeout cascades under burst load. FDAC-WS dynamically tunes per-workload concurrency limits $K_i(t)$ using real-time feedback.

## 2. Input Variables
For each workload $i \in \{\text{NER}, \text{RAG}, \text{FOOD\_RECOGNITION}\}$:
- $L_i$: EMA-smoothed p95 latency (ms)
- $L_{\text{target},i}$: Configured latency target (ms)
- $Q_i$: Current queue depth
- $Q_{\max,i}$: Maximum queue capacity
- $E_i$: Observed rolling error rate
- $E_{\text{target}}$: Configured error-rate target
- $C$: System CPU utilization (%)

## 3. Mathematical Formulation
Normalized workload pressure score:
$$P_i = w_L \left(\frac{L_i}{L_{\text{target},i}}\right) + w_Q \left(\frac{Q_i}{Q_{\max,i}}\right) + w_E \left(\frac{E_i}{E_{\text{target}}}\right)$$
Default experimental weights: $w_L = 0.5, w_Q = 0.3, w_E = 0.2$.

AIMD-inspired concurrency update:
- **Healthy** ($C \le C_{\text{healthy}}$, $P_i \le P_{\text{healthy}}$, $E_i < E_{\text{target}}$, $Q_i / Q_{\max,i} < Q_{\text{sat}}$):
  $$K_i(t+1) = \min(K_i(t) + \alpha, K_{i,\max})$$
- **Overloaded** ($C \ge C_{\text{overload}}$ or $E_i \ge E_{\text{overload}}$ or $Q_i / Q_{\max,i} \ge Q_{\text{sat}}$ or $P_i \ge P_{\text{overload}}$):
  $$K_i(t+1) = \max(K_{i,\min}, \lfloor \beta \cdot K_i(t) \rfloor)$$
Default experimental parameters: $\alpha = 1$, $\beta = 0.7$.

## 4. Pseudocode
```text
for each workload i at interval T:
    L_i <- EMA(raw_p95_i, ema_alpha)
    P_i <- compute_pressure(L_i, Q_i, E_i)
    if now - last_adj[i] < cooldown:
        hold
    elif is_overloaded(P_i, C, E_i, Q_i / Q_max_i):
        K_i <- max(K_min, floor(beta * K_i))
    elif is_healthy(P_i, C, E_i, Q_i / Q_max_i):
        K_i <- min(K_max, K_i + alpha)
```

## 5. Complexity & Limitations
- **Time Complexity:** $O(W)$ per control interval where $W = 3$ workloads.
- **Limitations:** Experimental weights ($0.5, 0.3, 0.2$) and $\alpha, \beta$ require empirical tuning per hardware profile.
