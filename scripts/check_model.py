# =============================================================
# [팀장 · 공통] scripts/check_model.py  →  worker/model.py 가 잘 동작하는지 확인
#  실행 (프로젝트 맨 위 폴더, 가상환경 켜진 상태)
#    python scripts/check_model.py                               모델만 불러와 보기
#    python scripts/check_model.py 사진1.jpeg 사진2.jpeg            예측해 보기
#    python scripts/check_model.py --heatmap 사진1.jpeg             Heatmap 도 만들어 보기 (팀원4)
#  확인할 것
#    1) 오류 없이 모델이 불러와지는지
#    2) 정상 사진은 정상, 폐렴 사진은 폐렴이 많이 나오는지 (정반대면 PNEUMONIA_INDEX 를 0 으로)
#    3) 한 장 예측 시간이 3초보다 훨씬 짧은지
# =============================================================
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from worker.heatmap import make_heatmap  # noqa: E402
from worker.model import MODEL_FILE, MODEL_NAME, get_predictor  # noqa: E402

args = sys.argv[1:]
want_heatmap = "--heatmap" in args
paths = [a for a in args if a != "--heatmap"]

start = time.perf_counter()
predictor = get_predictor()
print(f"모델 불러오기 성공: {MODEL_FILE.name} → 이름 {MODEL_NAME} ({time.perf_counter() - start:.2f}초)")

for path in paths:
    start = time.perf_counter()
    result = predictor.predict(path)
    label = "폐렴" if result["is_pneumonia"] else "정상"
    print(f"{Path(path).name}: {label}  confidence={result['confidence']}  "
          f"폐렴확률={result['pneumonia_probability']}  ({(time.perf_counter() - start) * 1000:.0f}ms)")
    if want_heatmap:
        image = make_heatmap(path)
        if image is None:
            print("   Heatmap: 아직 없음 (worker/heatmap.py 의 팀원4 구역이 비어 있어요)")
        else:
            out = Path("uploads") / "heatmap" / f"check_{Path(path).stem}.png"
            out.parent.mkdir(parents=True, exist_ok=True)
            image.save(out)
            print(f"   Heatmap 저장: {out}")
