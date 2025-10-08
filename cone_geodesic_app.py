import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

# ---------- 関数 ----------
def cone_geodesic(r=4, s=12, mode="AM", repeat=1):
    h = np.sqrt(s**2 - r**2)
    theta = 2 * np.pi * r / s  # 展開図の中心角

    # --- 展開図上の点設定 ---
    A = np.array([s, 0.0])
    if mode == "AM":
        alpha_OB = np.deg2rad(60)
        M = np.array([s/2, 0])
        # 反射点を計算
        ca, sa = np.cos(alpha_OB), np.sin(alpha_OB)
        u = np.array([ca, sa])
        proj = np.dot(M, u) * u
        M_ref = 2 * proj - M
        end_point = M_ref
    elif mode == "AA":
        total_angle = repeat * theta
        end_point = np.array([s*np.cos(total_angle), s*np.sin(total_angle)])
    else:
        raise ValueError("mode must be 'AM' or 'AA'")

    # --- 展開図上の線分 ---
    ts = np.linspace(0, 1, 400)
    seg = np.outer(1 - ts, A) + np.outer(ts, end_point)

    # --- 展開図→円錐の3D座標 ---
    def sector_to_cone(p):
        x, y = p
        rho = np.hypot(x, y)
        alpha = np.arctan2(y, x)
        u = np.clip(rho, 0, s)
        rc = (r/s) * u
        phi = (s/r) * alpha
        z = h * (1 - u/s)
        return np.array([rc*np.cos(phi), rc*np.sin(phi), z])

    curve = np.array([sector_to_cone(p) for p in seg])

    # --- 円錐ワイヤー ---
    phi = np.linspace(0, 2*np.pi, 100)
    u_vals = np.linspace(0, s, 60)
    Phi, U = np.meshgrid(phi, u_vals)
    R = (r/s)*U
    Xc = R*np.cos(Phi)
    Yc = R*np.sin(Phi)
    Zc = h*(1 - U/s)

    # ---------- 図の作成 ----------
    fig = plt.figure(figsize=(12,6))
    
    # 展開図
    ax1 = fig.add_subplot(1,2,1)
    ax1.plot([0, s*np.cos(theta)], [0, s*np.sin(theta)], 'k--', lw=0.7)
    ax1.plot([0, s], [0, 0], 'k--', lw=0.7)
    ax1.plot(seg[:,0], seg[:,1], 'r', lw=2)
    ax1.set_title("展開図（赤線が測地線）")
    ax1.set_aspect('equal')
    ax1.axis('off')

    # 立体図
    ax2 = fig.add_subplot(1,2,2, projection='3d')
    ax2.plot_wireframe(Xc, Yc, Zc, rstride=8, cstride=12, linewidth=0.5, alpha=0.4)
    ax2.plot(curve[:,0], curve[:,1], curve[:,2], 'b', lw=2)
    ax2.set_title("円錐上の測地線（3D表示）")
    ax2.set_box_aspect([1,1,1])
    ax2.view_init(elev=20, azim=-40)
    ax2.set_axis_off()

    st.pyplot(fig)

# ---------- Streamlit UI ----------
st.set_page_config(page_title="円錐の測地線シミュレーター", layout="wide")
st.title("🌀 円錐上の測地線シミュレーター")

col1, col2, col3 = st.columns(3)
r = col1.slider("底面半径 r (cm)", 1.0, 10.0, 4.0, 0.5)
s = col2.slider("母線の長さ s (cm)", r+1, 20.0, 12.0, 0.5)
mode = col3.radio("測地線タイプ", ["A→M型（中点に到達）", "A→A型（1周して戻る）"])
repeat = st.slider("A→A型の周回数", 1, 3, 1)

if mode.startswith("A→M"):
    cone_geodesic(r, s, mode="AM")
else:
    cone_geodesic(r, s, mode="AA", repeat=repeat)

st.markdown("---")
st.caption("© 2025 教育用シミュレーター / 円錐の測地線 可視化ツール")
