from pathlib import Path

SAMPLES = Path(__file__).resolve().parents[1] / "samples"
# Immutable packaged assets. A catalog row controls availability, not the filesystem path.
ASSETS = {
    "guide.pdf": ("pdf", "application/pdf"),
    "practice.pdf": ("pdf", "application/pdf"),
    "forces.png": ("image", "image/png"),
    "equilibrium.png": ("image", "image/png"),
    "motion.mp4": ("video", "video/mp4"),
    "octave.wav": ("audio", "audio/wav"),
}


def seed_resources(db):
    db.execute("ALTER TABLE collections ADD COLUMN title_zh TEXT")
    db.execute("ALTER TABLE resources ADD COLUMN title_zh TEXT")
    def insert(group, entries):
        db.executemany(
            "INSERT INTO resources(collection_id,title,title_zh,asset_path,downloaded) VALUES(?,?,?,?,?)",
            [(group, en, zh, path, saved) for en, zh, path, saved in entries],
        )

    insert(None, [("User Guide", "使用指南", "guide.pdf", 1)])
    for title, zh, entries in [
        ("Senior Physics", "Senior Physics", [
            ("Mechanics Practice", "力学练习", "practice.pdf", 1),
            ("Vertical Equilibrium", "竖直方向的平衡", "equilibrium.png", 0),
            ("Motion Observation", "运动观察", "motion.mp4", 0),
            ("Force Diagram", "受力图", "forces.png", 0),
            ("Pitch and Frequency", "音高与频率", "octave.wav", 0),
            ("Physics Field Guide", "物理学习指南", "guide.pdf", 0)]),
        ("My School / Class 01", "我的学校 / 01 班", [
            ("Class Worksheet", "班级练习", "practice.pdf", 0),
            ("Listening Exercise", "听辨练习", "octave.wav", 0)]),
    ]:
        group = db.execute("INSERT INTO collections(title,title_zh) VALUES(?,?)", (title, zh)).lastrowid
        insert(group, entries)
    insert(None, [("Forces on a Block", "物块受力图", "forces.png", 1),
                  ("Uniform Motion", "匀速直线运动", "motion.mp4", 1),
                  ("An Octave Apart", "相隔八度", "octave.wav", 1)])
