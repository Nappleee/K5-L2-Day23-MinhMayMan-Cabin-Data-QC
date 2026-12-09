"""kiem_cabin.py — script QC lô cabin, Day 23 · GĐ2 (bản học viên).

Chạy:   python src/kiem_cabin.py lo/CAB-B01 --out report.csv
Chấm thử trên lô luyện:  python src/kiem_cabin.py luyen/CAB-L01 --out r.csv
                         python src/cham_report.py r.csv luyen/dap_an_CAB-L01.csv

Mỗi dòng report là MỘT CÂU HỎI cho người kiểm, chưa phải kết luận (Day 21).
Cột report: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
  phan      : hoso | dms | oms
  doi_tuong : hoso -> tên file / consent_id / person_id / "ma_tran"
              dms  -> mã clip        oms -> image_id
  vi_tri    : dms  -> "start-end" (frame, tính cả hai đầu), để trống nếu cấp clip
              oms  -> "ann=<id>[;<id>...]"
              hoso -> tên cột liên quan: file | ghi_chu | consent_id | split; ô ma trận: "<phu_kien>|<light>"
  muc       : cao | tb | thap

Đã có sẵn (lấy từ script trong video Day 21, 22, 23):
  hoso_danh_tinh_co_ban, hoso_thieu_phieu_co_ban, dms_bang_su_kien, oms_bai1_co_ban
Phần TODO-1 … TODO-7 là phần bắt buộc của Lab. Phần TUỲ CHỌN (+) có điểm cộng.
Được nhờ trợ lý AI viết code, nhưng: quy tắc lấy từ guideline, không để AI đoán;
chạy thử trên dòng sai cố ý và dòng đúng trước khi tin; không dán ảnh mặt vào AI.
"""
import argparse, csv, json, math, os, re, statistics
from collections import Counter, defaultdict

from cabin_chuan import (GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, SKELETON, EAR_DIEM, GHE,
                         THUOC_TINH_PERSON, CAP_POSE, MOC_DAU, NGUONG_POSE_VISIBLE,
                         doc_csv, ear_mat, mar, runs, doc_coco)

FLAGS = []
def flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    FLAGS.append(dict(phan=phan, doi_tuong=str(doi_tuong), vi_tri=vi_tri, quy_tac=quy_tac,
                      muc=muc, bai=bai, chi_tiet=chi_tiet))

def gop_frame(frames, gap=1):
    """[3,4,5,9,10] -> [[3,5],[9,10]]: gộp frame liền nhau để báo theo đoạn."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return out

# =====================================================================
# Nạp lô — đã viết sẵn, không cần sửa
# =====================================================================
def nap_lo(lo):
    L = {}
    hd, dd, od = (os.path.join(lo, x) for x in ("hoso", "dms", "oms"))
    L["manifest"] = doc_csv(os.path.join(hd, "manifest.csv"))
    L["nguoi"] = {r["person_id"]: r for r in doc_csv(os.path.join(hd, "nguoi_tham_gia.csv"))}
    L["phieu"] = {r["consent_id"]: r for r in doc_csv(os.path.join(hd, "phieu_dong_y.csv"))}
    L["chia_tap"] = {r["file"]: r["split"] for r in doc_csv(os.path.join(hd, "chia_tap.csv"))}
    L["kich_ban"] = {r["scenario"]: r for r in doc_csv(os.path.join(hd, "kich_ban.csv"))}
    L["muc_tieu"] = json.load(open(os.path.join(hd, "muc_tieu.json"), encoding="utf-8"))
    # DMS
    L["frames"] = defaultdict(list)                    # clip -> list dòng frames.csv (đã sắp theo frame)
    for r in doc_csv(os.path.join(dd, "frames.csv")):
        L["frames"][r["clip"]].append(r)
    for c in L["frames"]:
        L["frames"][c].sort(key=lambda r: int(r["frame"]))
    L["events"] = defaultdict(list)                    # clip -> list dòng events.csv
    for r in doc_csv(os.path.join(dd, "events.csv")):
        L["events"][r["clip"]].append(r)
    L["diem"] = defaultdict(list)                      # (clip, frame) -> list dòng face_points.csv
    with open(os.path.join(dd, "face_points.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            L["diem"][(r["clip"], int(r["frame"]))].append(r)
    # OMS
    L["coco"], L["ten_lop"] = doc_coco(os.path.join(od, "instances_default.json"))
    L["anh"] = defaultdict(list)                       # image_id -> list annotation
    for a in L["coco"]["annotations"]:
        L["anh"][a["image_id"]].append(a)
    L["pose"] = defaultdict(dict)                      # person_ann_id -> {point: dòng pose_points.csv}
    for r in doc_csv(os.path.join(od, "pose_points.csv")):
        L["pose"][int(r["person_ann_id"])][int(r["point"])] = r
    L["vung_ghe"] = json.load(open(os.path.join(od, "so_do_ghe.json"), encoding="utf-8"))["vung"]
    return L

def diem_dung_duoc(L, clip, frame):
    """dict point_id -> (x, y) cho các điểm có toạ độ và không Outside."""
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"][(clip, frame)] if p["x"] != "" and p["outside"] == "0"}

# =====================================================================
# ĐÃ CÓ SẴN — bản cơ bản theo video
# =====================================================================
def hoso_danh_tinh_co_ban(L):
    """Video Day 23 · chặng 2: check_danh_tinh.py. Bắt Ho_Ten và toạ độ GPS thực sự."""
    bt_ten = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+")
    bt_gps = re.compile(r"(?:GPS|gps)[^0-9\n]{0,12}\d{1,2}\.\d{3,}\s*[,; ]\s*\d{2,3}\.\d{3,}")
    for r in L["manifest"]:
        txt = r["file"] + " " + r["ghi_chu"]
        if bt_ten.search(txt):
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh_ten", "cao", "Ô 2", "Nghi lộ tên thật (Ho_Ten)")
        if bt_gps.search(txt):
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh_gps", "cao", "Ô 2", "Nghi lộ toạ độ GPS")

def hoso_thieu_phieu_co_ban(L):
    """Video: ai chưa có mã phiếu thì in THIEU PHIEU. (Bản này còn ngây thơ — xem TODO-1.)"""
    for r in L["manifest"]:
        if not r["consent_id"]:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "THIEU PHIEU")

def dms_bang_su_kien(L):
    """Video Day 21 · chặng 5: check_events.py (đã sửa: nhắm mắt <= 15 frame là quá ngắn)."""
    for clip, evs in L["events"].items():
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s:
                flag("dms", clip, f"{t}-{s}", "end_nho_hon_start", "cao", "DMS", f"dòng {e['row']}: end < start")
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                flag("dms", clip, f"{s}-{t}", "su_kien_qua_ngan", "cao", "DMS", f"dòng {e['row']}: {ten} {t-s+1} frame")

def oms_bai1_co_ban(L):
    """Video Day 22 (kiem_oms.py) + Day 23 (check_oms.py đã sửa: chỉ đếm person, trừ 1 người lớn + 1 trẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        ghe = defaultdict(list)
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            at = a.get("attributes", {})
            thieu = [k for k in ("seat", "age", "belt") if not at.get(k)]
            if thieu:
                flag("oms", img, f"ann={a['id']}", "thieu_thuoc_tinh", "cao", "Bài 1", "THIEU " + ",".join(thieu))
            if at.get("age") == "child" and at.get("seat") == "S1":
                flag("oms", img, f"ann={a['id']}", "tre_ghe_lai", "cao", "Bài 1", "TRE O GHE LAI")
            if at.get("seat"):
                ghe[at["seat"]].append(a)
        for s, ps in ghe.items():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                flag("oms", img, "ann=" + ";".join(str(p["id"]) for p in ps), "trung_ghe", "cao", "Bài 1", f"ghế {s}: {tuoi}")

# =====================================================================
# TODO — BẮT BUỘC
# =====================================================================
def todo1_hoso_phieu(L):
    """TODO-1 (Ô 2). Thay hoso_thieu_phieu_co_ban bằng kiểm phiếu thật sự:
    - chỉ clip source=real mới cần phiếu (synthetic không có người thật);
    - consent_id phải có trong phieu_dong_y.csv và đúng person_id của clip;
    - phiếu hợp lệ: đủ 6 ô tick (muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi),
      nguoi_tick = nguoi_tham_gia (tự nguyện), trang_thai khác da_rut.
    """
    sau_o = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")
    for r in L["manifest"]:
        if r["source"] != "real":
            continue
        fname = r["file"]
        cid = r["consent_id"].strip()
        pid = r["person_id"].strip()
        if not cid:
            flag("hoso", fname, "consent_id", "thieu_phieu", "cao", "Ô 2", "Clip thật thiếu consent_id")
            continue
        p = L["phieu"].get(cid)
        if p is None:
            flag("hoso", fname, "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2",
                 f"Mã phiếu {cid} không tồn tại trong phieu_dong_y.csv")
            continue
        if p["person_id"] != pid:
            flag("hoso", fname, "consent_id", "phieu_sai_nguoi", "cao", "Ô 2",
                 f"Phiếu {cid} thuộc {p['person_id']}, manifest ghi {pid}")
        ly_do = []
        if p["trang_thai"] == "da_rut" or p["trang_thai"] != "hieu_luc":
            ly_do.append(f"trang_thai={p['trang_thai']}")
        thieu_o = [k for k in sau_o if p.get(k) != "1"]
        if thieu_o:
            ly_do.append("thiếu tick: " + ",".join(thieu_o))
        if p.get("nguoi_tick") != "nguoi_tham_gia":
            ly_do.append(f"nguoi_tick={p.get('nguoi_tick')}")
        if ly_do:
            flag("hoso", fname, "consent_id", "phieu_khong_hop_le", "cao", "Ô 2",
                 f"Phiếu {cid}: " + "; ".join(ly_do))


def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv: synthetic không được nằm ở test; một person_id không được có clip ở cả train và test
       (báo doi_tuong = person_id).
    b) Ma trận phủ: đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv
       qua person_id. Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", "kinh|ham", "o_thieu", ...).
    """
    tap_theo_nguoi = defaultdict(set)
    dem_o = Counter()
    for r in L["manifest"]:
        fname = r["file"]
        sp = L["chia_tap"].get(fname, "")
        if r["source"] != "real":
            if sp == "test":
                flag("hoso", fname, "split", "synth_trong_test", "cao", "Ô 3",
                     "Dữ liệu synthetic nằm trong tập test")
            continue
        pid = r["person_id"].strip()
        if pid and sp:
            tap_theo_nguoi[pid].add(sp)
        if pid in L["nguoi"]:
            pk = L["nguoi"][pid]["phu_kien"]
            dem_o[(pk, r["light"])] += 1

    for pid, sps in sorted(tap_theo_nguoi.items()):
        if "train" in sps and "test" in sps:
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 1",
                 f"{pid} xuất hiện ở cả train và test")

    muc_tieu = L["muc_tieu"]["muc_tieu_moi_o"]
    for pk in L["muc_tieu"]["hang"]:
        for lt in L["muc_tieu"]["cot"]:
            sl = dem_o[(pk, lt)]
            if sl < muc_tieu:
                flag("hoso", "ma_tran", f"{pk}|{lt}", "o_thieu", "tb", "Ô 1",
                     f"ô {pk} × {lt}: {sl} clip thật < mục tiêu {muc_tieu}")


def todo3_dms_su_kien_vs_frame(L):
    """TODO-3 (DMS). Đối chiếu hai chiều giữa events.csv và nhãn từng frame + giá trị hợp lệ + chồng lấn."""
    anh_xa = [
        ("eyes_closed", "eye", "closed", SO_FRAME_TOI_THIEU["eyes_closed"]),
        ("yawn", "mouth", "yawn", SO_FRAME_TOI_THIEU["yawn"]),
        ("phone", "gaze", "phone", SO_FRAME_TOI_THIEU["phone"]),
    ]
    for clip, frs in L["frames"].items():
        # 1) Nhãn frame ngoài GIA_TRI
        f_sai = []
        for r in frs:
            for cot, tap in GIA_TRI.items():
                if r.get(cot, "") not in tap:
                    f_sai.append(int(r["frame"]))
                    break
        for a, b in gop_frame(f_sai):
            flag("dms", clip, f"{a}-{b}", "gia_tri_khong_hop_le", "cao", "DMS",
                 f"Nhãn frame ngoài tập GIA_TRI ({a}-{b})")

        by_frame = {int(r["frame"]): r for r in frs}
        evs = L["events"].get(clip, [])

        # 2) Hai sự kiện cùng loại chồng nhau
        theo_loai = defaultdict(list)
        theo_loai_phu = defaultdict(list)
        for e in evs:
            s, t = int(e["start"]), int(e["end"])
            theo_loai_phu[e["event"]].append((min(s, t), max(s, t), e["row"]))
            if t >= s:
                theo_loai[e["event"]].append((s, t, e["row"]))
        for ten, ds in theo_loai.items():
            ds.sort()
            for i in range(1, len(ds)):
                ps, pt, prow = ds[i - 1]
                cs, ct, crow = ds[i]
                if cs <= pt:
                    flag("dms", clip, f"{cs}-{min(pt, ct)}", "chong_lan", "cao", "DMS",
                         f"{ten} dòng {prow} ({ps}-{pt}) chồng dòng {crow} ({cs}-{ct})")

        # 3) Sự kiện -> kiểm nhãn frame (bỏ qua sự kiện end<start hoặc quá ngắn đã được báo riêng)
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s or (t - s + 1) < SO_FRAME_TOI_THIEU.get(ten, 1):
                continue
            doan = [by_frame[f] for f in range(s, t + 1) if f in by_frame]
            if not doan:
                continue
            if ten == "eyes_closed":
                so_mo = sum(1 for r in doan if r["eye"] == "open")
                if so_mo > 0:
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {e['row']}: eyes_closed có {so_mo} frame eye=open")
            elif ten == "yawn":
                so_ngap = sum(1 for r in doan if r["mouth"] == "yawn")
                if so_ngap < len(doan) / 2:
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {e['row']}: yawn chỉ có {so_ngap}/{len(doan)} frame mouth=yawn")
            elif ten == "phone":
                so_dt = sum(1 for r in doan if r["gaze"] == "phone")
                if so_dt < len(doan) / 2:
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {e['row']}: phone chỉ có {so_dt}/{len(doan)} frame gaze=phone")

        # 4) Đoạn frame kéo dài -> thiếu sự kiện
        for ten, cot, gtri, min_f in anh_xa:
            day = [r[cot] == gtri for r in frs]
            ds_ev = theo_loai_phu.get(ten, [])
            for i0, i1 in runs(day):
                dai = i1 - i0 + 1
                if dai < min_f:
                    continue
                f0, f1 = int(frs[i0]["frame"]), int(frs[i1]["frame"])
                phu = sum(
                    1 for f in range(f0, f1 + 1)
                    if any(es <= f <= et for es, et, _ in ds_ev)
                )
                if phu < dai / 2:
                    flag("dms", clip, f"{f0}-{f1}", "frame_thieu_su_kien", "cao", "DMS",
                         f"{cot}={gtri} liên tục {dai} frame ({f0}-{f1}) thiếu sự kiện {ten}")


def todo4_dms_ear(L):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP."""
    for clip, frs in L["frames"].items():
        diems = [diem_dung_duoc(L, clip, int(r["frame"])) for r in frs]
        khung_co = set()
        for mat in ("mattrai", "matphai"):
            ears = [ear_mat(d, mat) for d in diems]
            ear_mo = [v for r, v in zip(frs, ears) if r["eye"] == "open" and v is not None]
            if not ear_mo:
                continue
            nguong = 0.45 * statistics.median(ear_mo)
            sai = [r["eye"] == "open" and v is not None and v < nguong for r, v in zip(frs, ears)]
            for i0, i1 in runs(sai):
                if i1 - i0 + 1 >= 5:
                    for idx in range(i0, i1 + 1):
                        khung_co.add(int(frs[idx]["frame"]))
        for a, b in gop_frame(khung_co):
            flag("dms", clip, f"{a}-{b}", "ear_vs_nhan", "tb", "DMS×Bài 3",
                 f"eye=open nhưng EAR < 45% trung vị mắt mở của clip ({a}-{b})")


def todo5_bai3_cau_truc(L):
    """TODO-5 (Bài 3, Facial Landmark 50). Kiểm cấu trúc 50 điểm mỗi frame."""
    for clip, frs in L["frames"].items():
        f_trung, f_thieu, f_oo, f_dao = [], [], [], []
        for r in frs:
            f = int(r["frame"])
            pts = L["diem"].get((clip, f), [])
            if not pts:
                continue
            # 1) Trùng point_id trong cùng group
            seen = set()
            trung = False
            for p in pts:
                k = (p["group"], p["point_id"])
                if k in seen:
                    trung = True
                    break
                seen.add(k)
            if trung:
                f_trung.append(f)
            # 2) Thiếu hẳn skeleton
            co_skel = {p["skeleton"] for p in pts}
            if set(SKELETON) - co_skel:
                f_thieu.append(f)
            # 3) Vừa occluded=1 vừa outside=1
            if any(p["occluded"] == "1" and p["outside"] == "1" for p in pts):
                f_oo.append(f)
            # 4) Đảo trái/phải theo ảnh
            d = diem_dung_duoc(L, clip, f)
            mt = [d[i][0] for i in SKELETON["mattrai"] if i in d]
            mp = [d[i][0] for i in SKELETON["matphai"] if i in d]
            lt = [d[i][0] for i in SKELETON["longmaytrai"] if i in d]
            lp = [d[i][0] for i in SKELETON["longmayphai"] if i in d]
            if (mt and mp and statistics.mean(mt) > statistics.mean(mp)) or (
                lt and lp and statistics.mean(lt) > statistics.mean(lp)
            ):
                f_dao.append(f)

        for a, b in gop_frame(f_trung):
            flag("dms", clip, f"{a}-{b}", "trung_point_id", "cao", "Bài 3",
                 f"Point ID bị lặp trong cùng group ({a}-{b})")
        for a, b in gop_frame(f_thieu):
            flag("dms", clip, f"{a}-{b}", "thieu_skeleton", "cao", "Bài 3",
                 f"Thiếu skeleton trong 50 điểm mặt ({a}-{b})")
        for a, b in gop_frame(f_oo):
            flag("dms", clip, f"{a}-{b}", "occ_va_out", "cao", "Bài 3",
                 f"Điểm vừa occluded=1 vừa outside=1 ({a}-{b})")
        for a, b in gop_frame(f_dao):
            flag("dms", clip, f"{a}-{b}", "dao_trai_phai", "cao", "Bài 3",
                 f"Đảo trái/phải mắt hoặc lông mày theo ảnh ({a}-{b})")


def _ve_mat_na(ann, w, h):
    from PIL import Image, ImageDraw
    import numpy as np
    im = Image.new("L", (w, h), 0)
    dr = ImageDraw.Draw(im)
    for poly in ann.get("segmentation", []):
        if len(poly) >= 6:
            pts = [(poly[i], poly[i + 1]) for i in range(0, len(poly), 2)]
            dr.polygon(pts, fill=1)
    return np.array(im, dtype=bool)


def todo6_bai2_mat_na(L):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat)."""
    ten = L["ten_lop"]
    kich_thuoc = {im["id"]: (im["width"], im["height"]) for im in L["coco"]["images"]}
    for img, anns in L["anh"].items():
        w, h = kich_thuoc[img]
        persons = [a for a in anns if ten[a["category_id"]] == "person"]
        belts = [a for a in anns if ten[a["category_id"]] == "seatbelt"]
        ghe_co_cheo = {
            b.get("attributes", {}).get("seat")
            for b in belts if b.get("attributes", {}).get("part") == "diagonal"
        }
        # 1) person belt=fastened mà ghế không có mặt nạ diagonal (bỏ qua nếu có mặt nạ diagonal phủ lên box hoặc hai vai đều bị che)
        diag_belts = [b for b in belts if b.get("attributes", {}).get("part") == "diagonal"]
        for p in persons:
            at = p.get("attributes", {})
            if at.get("belt") != "fastened":
                continue
            if at.get("seat") in ghe_co_cheo:
                continue
            px, py, pw, ph = p["bbox"]
            co_day_chong = any(
                not (b["bbox"][0] + b["bbox"][2] < px or b["bbox"][0] > px + pw
                     or b["bbox"][1] + b["bbox"][3] < py or b["bbox"][1] > py + ph)
                for b in diag_belts
            )
            if co_day_chong:
                continue
            pose = L["pose"].get(p["id"], {})
            vai_vis = any(
                pt in pose and pose[pt]["x"] != "" and pose[pt]["occluded"] == "0" and pose[pt]["outside"] == "0"
                for pt in (6, 7)
            )
            if pose and not vai_vis:
                continue
            flag("oms", img, f"ann={p['id']}", "thieu_mat_na", "cao", "Bài 2",
                 f"Ghế {at.get('seat')} belt=fastened nhưng thiếu mặt nạ diagonal")

        masks = {b["id"]: _ve_mat_na(b, w, h) for b in belts}
        # 2) Cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> phủ tay
        for b in belts:
            if b.get("attributes", {}).get("part") != "diagonal":
                continue
            m = masks[b["id"]]
            for p in persons:
                pose = L["pose"].get(p["id"], {})
                for pt_id in (10, 11):
                    r = pose.get(pt_id)
                    if not r or r["x"] == "" or r["occluded"] == "1" or r["outside"] == "1":
                        continue
                    px, py = int(round(float(r["x"]))), int(round(float(r["y"])))
                    if 0 <= px < w and 0 <= py < h and m[py, px]:
                        flag("oms", img, f"ann={b['id']};{p['id']}", "mat_na_phu_tay", "cao", "Bài 2",
                             f"Mặt nạ dây #{b['id']} phủ cổ tay (point {pt_id}) của person #{p['id']}")
                        break

        # 3) Hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn
        for i in range(len(belts)):
            m1 = masks[belts[i]["id"]]
            a1 = int(m1.sum())
            if a1 == 0:
                continue
            for j in range(i + 1, len(belts)):
                m2 = masks[belts[j]["id"]]
                a2 = int(m2.sum())
                if a2 == 0:
                    continue
                giao = int((m1 & m2).sum())
                if giao / min(a1, a2) > 0.30:
                    flag("oms", img, f"ann={belts[i]['id']};{belts[j]['id']}", "mat_na_trung", "cao", "Bài 2",
                         f"Hai mặt nạ dây trùng {giao / min(a1, a2):.0%} diện tích mặt nạ nhỏ hơn")


def todo7_bai4_pose(L):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            pid = a["id"]
            pose = L["pose"].get(pid, {})
            if not pose:
                flag("oms", img, f"ann={pid}", "thieu_pose", "cao", "Bài 4",
                     "Person không có skeleton pose")
                continue
            # 1) Vừa occluded=1 vừa outside=1
            oo = [pt for pt, r in pose.items() if r["occluded"] == "1" and r["outside"] == "1"]
            if oo:
                flag("oms", img, f"ann={pid}", "pose_occ_out", "cao", "Bài 4",
                     f"Pose có điểm vừa occluded vừa outside: {sorted(oo)}")
            # 2) Dưới 6 điểm Visible mà scope != UNCERTAIN_SCOPE (khi còn mốc đầu 1–5)
            vis = sum(1 for r in pose.values()
                      if r["x"] != "" and r["occluded"] == "0" and r["outside"] == "0")
            co_dau = any(
                pt in pose and pose[pt]["x"] != "" and pose[pt]["outside"] == "0"
                for pt in MOC_DAU
            )
            scope = next((r["scope"] for r in pose.values() if r.get("scope")), "")
            if vis < NGUONG_POSE_VISIBLE and co_dau and scope != "UNCERTAIN_SCOPE":
                flag("oms", img, f"ann={pid}", "pose_thieu_scope", "tb", "Bài 4",
                     f"Chỉ {vis}/17 điểm Visible nhưng thiếu UNCERTAIN_SCOPE")
            # 3) Đảo L/R vai (6,7) hoặc hông (12,13)
            dao = []
            for r_id, l_id in ((6, 7), (12, 13)):
                pr, pl = pose.get(r_id), pose.get(l_id)
                if (pr and pl and pr["x"] != "" and pl["x"] != ""
                        and pr["outside"] == "0" and pl["outside"] == "0"):
                    if float(pl["x"]) > float(pr["x"]):
                        dao.append(f"{l_id}/{r_id}")
            if dao:
                flag("oms", img, f"ann={pid}", "pose_dao_lr", "cao", "Bài 4",
                     f"Đảo L/R theo ảnh tại cặp {', '.join(dao)} (L phải bên trái ảnh)")

# =====================================================================
# TUỲ CHỌN (+)
# =====================================================================
def tuychon_danh_tinh_nang_cao(L):
    """(+) Bắt cả 'tran.thi.binh_...' (họ phổ biến, chữ thường), toạ độ không có chữ GPS,
    biển số kiểu 30A-512.34. Và đừng cờ 'GPS tắt' — không có toạ độ thì không lộ vị trí."""
    bt_ten_thuong = re.compile(
        r"(?:^|[^a-z])(?:nguyen|tran|le|pham|hoang|huynh|phan|vu|vo|dang|bui|do|ho|ngo|duong|ly)[._-][a-z]+[._-][a-z]+"
    )
    bt_gps_co_chu = re.compile(r"(?:GPS|gps)[^0-9\n]{0,12}\d{1,2}\.\d{3,}\s*[,; ]\s*\d{2,3}\.\d{3,}")
    bt_toa_do = re.compile(r"\b\d{1,2}\.\d{3,}\s*[,; ]\s*\d{2,3}\.\d{3,}\b")
    bt_bien_so = re.compile(r"\b\d{2}[A-Z]{1,2}\d?[- ]?\d{3}\.\d{2}\b|\b\d{2}[A-Z]-\d{4,5}\b")
    for r in L["manifest"]:
        txt = r["file"] + " " + r["ghi_chu"]
        if bt_ten_thuong.search(txt):
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh_ten_nang_cao", "cao", "Ô 2",
                 "Nghi lộ tên thật dạng chữ thường")
        if bt_toa_do.search(txt) and not bt_gps_co_chu.search(txt):
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh_gps_nang_cao", "cao", "Ô 2",
                 "Nghi lộ toạ độ GPS không kèm chữ GPS")
        if bt_bien_so.search(txt):
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh_bien_so", "cao", "Ô 2",
                 "Nghi lộ biển số xe")


def tuychon_dms_mar_kich_ban(L):
    """(+) MAR (môi trong 42/46, 44/48) cao >= 10 frame mà mouth không phải yawn; số sự kiện
    theo kich_ban.csv (cột su_kien_ky_vong) khác số sự kiện đã gán -> cờ cấp clip (vi_tri trống)."""
    # 1) MAR cao >= 10 frame mà mouth != yawn
    for clip, frs in L["frames"].items():
        mars = [mar(diem_dung_duoc(L, clip, int(r["frame"]))) for r in frs]
        sai = [r["mouth"] != "yawn" and v is not None and v > 0.65 for r, v in zip(frs, mars)]
        for i0, i1 in runs(sai):
            if i1 - i0 + 1 >= 10:
                f0, f1 = int(frs[i0]["frame"]), int(frs[i1]["frame"])
                flag("dms", clip, f"{f0}-{f1}", "mar_vs_nhan", "tb", "DMS×Bài 3",
                     f"MAR > 0.65 liên tục {i1 - i0 + 1} frame ({f0}-{f1}) nhưng mouth != yawn")

    # 2) Lệch kịch bản
    kb_cua_clip = {}
    for r in L["manifest"]:
        c = os.path.splitext(r["file"])[0]
        if c in L["frames"]:
            kb_cua_clip[c] = r["scenario"]
    for clip, scen in kb_cua_clip.items():
        kb = L["kich_ban"].get(scen)
        if not kb or not kb.get("su_kien_ky_vong"):
            continue
        ky_vong = {}
        for muc in re.split(r"[;,]", kb["su_kien_ky_vong"]):
            muc = muc.strip()
            if "=" in muc:
                k, v = muc.split("=", 1)
                if v.strip().isdigit():
                    ky_vong[k.strip()] = int(v.strip())
        if not ky_vong:
            continue
        thuc_te = Counter(e["event"] for e in L["events"].get(clip, []) if int(e["end"]) >= int(e["start"]))
        lech = [f"{k}: kỳ vọng {v}, có {thuc_te.get(k, 0)}" for k, v in ky_vong.items() if thuc_te.get(k, 0) != v]
        if lech:
            flag("dms", clip, "", "lech_kich_ban", "thap", "DMS",
                 f"Kịch bản {scen} lệch số sự kiện: " + "; ".join(lech))


def tuychon_oms_nang_cao(L):
    """(+) seat theo hông; belt=fastened mà hai vai không Visible và không có mặt nạ;
    person nằm trong box child_seat nhưng khác seat; child_seat không có trẻ."""
    ten = L["ten_lop"]
    vung = L["vung_ghe"]
    for img, anns in L["anh"].items():
        persons = [a for a in anns if ten[a["category_id"]] == "person"]
        cseats = [a for a in anns if ten[a["category_id"]] == "child_seat"]
        belts = [a for a in anns if ten[a["category_id"]] == "seatbelt"]
        ghe_co_day = {b.get("attributes", {}).get("seat") for b in belts}

        for p in persons:
            at = p.get("attributes", {})
            pose = L["pose"].get(p["id"], {})
            # 1) seat theo hông (trung điểm 12-13)
            p12, p13 = pose.get(12), pose.get(13)
            if (p12 and p13 and p12["x"] != "" and p13["x"] != ""
                    and p12["outside"] == "0" and p13["outside"] == "0"):
                hx = (float(p12["x"]) + float(p13["x"])) / 2
                hy = (float(p12["y"]) + float(p13["y"])) / 2
                ghe_hong = next(
                    (g for g, (x1, y1, x2, y2) in vung.items() if x1 <= hx <= x2 and y1 <= hy <= y2),
                    None,
                )
                if ghe_hong and at.get("seat") and ghe_hong != at.get("seat"):
                    flag("oms", img, f"ann={p['id']}", "seat_theo_hong", "tb", "Bài 1",
                         f"Hông ở vùng {ghe_hong} nhưng nhãn seat={at.get('seat')}")

            # 2) belt=fastened mà hai vai (6,7) đều không Visible và không thấy mặt nạ dây trên ghế
            if at.get("belt") == "fastened":
                vai_vis = any(
                    pt in pose and pose[pt]["x"] != "" and pose[pt]["occluded"] == "0" and pose[pt]["outside"] == "0"
                    for pt in (6, 7)
                )
                if not vai_vis and at.get("seat") not in ghe_co_day:
                    flag("oms", img, f"ann={p['id']}", "belt_khong_can_cu", "tb", "Bài 1",
                         f"belt=fastened tại {at.get('seat')} nhưng hai vai bị che và không thấy dây")

        # 3) person nằm trong box child_seat nhưng khác seat; 4) child_seat không có trẻ
        for cs in cseats:
            cx, cy, cw, ch = cs["bbox"]
            cs_seat = cs.get("attributes", {}).get("seat")
            co_tre = False
            for p in persons:
                px, py, pw, ph = p["bbox"]
                pcx, pcy = px + pw / 2, py + ph / 2
                trong = cx <= pcx <= cx + cw and cy <= pcy <= cy + ch
                p_at = p.get("attributes", {})
                if trong and cs_seat and p_at.get("seat") and p_at.get("seat") != cs_seat:
                    flag("oms", img, f"ann={p['id']};{cs['id']}", "ghe_tre_lech", "tb", "Bài 1",
                         f"Person #{p['id']} ({p_at.get('seat')}) nằm trong child_seat #{cs['id']} ({cs_seat})")
                if p_at.get("age") == "child" and (trong or p_at.get("seat") == cs_seat):
                    co_tre = True
            if not co_tre:
                flag("oms", img, f"ann={cs['id']}", "ghe_tre_khong_tre", "thap", "Bài 1",
                     f"child_seat #{cs['id']} ({cs_seat}) không có nhãn person age=child — mở ảnh kiểm tra")


def tuychon_bai3_vi_tri(L):
    """(+) điểm ngoài hộp mặt; skeleton nhảy > 10% bề rộng mặt giữa hai frame;
    thứ tự dọc mắt < mũi < miệng (mức thấp: mặt ngửa với camera táp-lô là hợp lệ)."""
    for clip, frs in L["frames"].items():
        f_ngoai, f_nhay, f_doc = [], [], []
        tam_truoc = {}
        dao_truoc = False
        for r in frs:
            f = int(r["frame"])
            x1, y1, x2, y2 = float(r["face_x1"]), float(r["face_y1"]), float(r["face_x2"]), float(r["face_y2"])
            fw = max(1.0, x2 - x1)
            d = diem_dung_duoc(L, clip, f)
            if not d:
                tam_truoc = {}
                dao_truoc = False
                continue
            # 1) Điểm ngoài hộp mặt (nới 5px)
            co_ngoai = any(px < x1 - 5 or px > x2 + 5 or py < y1 - 5 or py > y2 + 5 for px, py in d.values())
            if co_ngoai:
                f_ngoai.append(f)
            # Kiểm tra đảo trái/phải để không báo trùng nhay_diem tại biên đảo
            mt = [d[i][0] for i in SKELETON["mattrai"] if i in d]
            mp = [d[i][0] for i in SKELETON["matphai"] if i in d]
            dao_nay = bool(mt and mp and statistics.mean(mt) > statistics.mean(mp))
            # 2) Nhảy skeleton > 10% bề rộng mặt (dùng trung vị dịch chuyển từng điểm trong skeleton)
            nhay = False
            for sk, ps in SKELETON.items():
                ds = {i: d[i] for i in ps if i in d and x1 - 5 <= d[i][0] <= x2 + 5 and y1 - 5 <= d[i][1] <= y2 + 5}
                if sk in tam_truoc and not dao_nay and not dao_truoc:
                    chung = [i for i in ds if i in tam_truoc[sk]]
                    if len(chung) >= 3:
                        dvs = [math.hypot(ds[i][0] - tam_truoc[sk][i][0], ds[i][1] - tam_truoc[sk][i][1]) for i in chung]
                        if statistics.median(dvs) > 0.10 * fw:
                            nhay = True
                tam_truoc[sk] = ds
            if nhay:
                f_nhay.append(f)
            dao_truoc = dao_nay
            # 3) Thứ tự dọc: mắt < mũi < miệng
            ymat = [d[i][1] for i in SKELETON["mattrai"] + SKELETON["matphai"] if i in d]
            ymui = [d[i][1] for i in SKELETON["songmui"] if i in d]
            ymieng = [d[i][1] for i in SKELETON["moingoai"] + SKELETON["moitrong"] if i in d]
            if ymat and ymui and ymieng:
                if not (statistics.mean(ymat) < statistics.mean(ymui) < statistics.mean(ymieng)):
                    f_doc.append(f)

        for a, b in gop_frame(f_ngoai):
            flag("dms", clip, f"{a}-{b}", "diem_ngoai_hop", "tb", "Bài 3",
                 f"Có điểm landmark nằm ngoài hộp mặt ({a}-{b})")
        for a, b in gop_frame(f_nhay):
            flag("dms", clip, f"{a}-{b}", "nhay_diem", "tb", "Bài 3",
                 f"Skeleton nhảy > 10% bề rộng mặt giữa hai frame ({a}-{b})")
        for a, b in gop_frame(f_doc):
            flag("dms", clip, f"{a}-{b}", "thu_tu_doc", "thap", "Bài 3",
                 f"Thứ tự dọc mắt < mũi < miệng bị đảo ({a}-{b}) — kiểm tra góc ngửa mặt")

# =====================================================================
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lo"); ap.add_argument("--out", default="report.csv")
    a = ap.parse_args()
    L = nap_lo(a.lo)
    for fn in (hoso_danh_tinh_co_ban, dms_bang_su_kien, oms_bai1_co_ban,
               todo1_hoso_phieu, todo2_hoso_chia_tap_ma_tran, todo3_dms_su_kien_vs_frame, todo4_dms_ear,
               todo5_bai3_cau_truc, todo6_bai2_mat_na, todo7_bai4_pose,
               tuychon_danh_tinh_nang_cao, tuychon_dms_mar_kich_ban, tuychon_oms_nang_cao, tuychon_bai3_vi_tri):
        fn(L)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"])
        w.writeheader(); w.writerows(FLAGS)
    c = Counter((x["phan"], x["quy_tac"]) for x in FLAGS)
    print(f"{len(FLAGS)} cờ -> {a.out}")
    for (p, q), n in sorted(c.items()):
        print(f"  {p:5s} {q:22s} {n}")

if __name__ == "__main__":
    main()
