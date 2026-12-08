# =============================================================
# [팀원5] scripts/evaluate_model.py  →  모델 성능 평가 (NFR-PRED-001)
#  해커톤 테스트 데이터로 Recall(민감도), Accuracy 를 계산하고, 폐렴 판정 기준값별로 비교해요.
#  실행 (프로젝트 맨 위 폴더, 가상환경 켜진 상태):
#    python scripts/evaluate_model.py 테스트폴더경로
#    python scripts/evaluate_model.py 테스트폴더경로 --thresholds 0.3 0.4 0.5 0.6
#  테스트폴더 안에는 NORMAL, PNEUMONIA 폴더가 있어야 해요 (예: chest_xray/test).
# =============================================================
import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg"}
RECALL_GOAL = 0.90        # NFR-PRED-001: Recall 최소 0.90
ACCURACY_GOAL = 0.80      # 보조 지표: Accuracy 0.80 이상


def confusion(labels: list[int], probabilities: list[float], threshold: float) -> dict:
    """정답(1=폐렴, 0=정상)과 폐렴 확률로 TP, FP, FN, TN 세기"""
    tp = fp = fn = tn = 0
    for label, probability in zip(labels, probabilities):
        predicted = 1 if probability >= threshold else 0
        if predicted == 1 and label == 1:
            tp += 1          # 폐렴을 폐렴으로
        elif predicted == 1 and label == 0:
            fp += 1          # 정상을 폐렴으로 (오진)
        elif predicted == 0 and label == 1:
            fn += 1          # 폐렴을 정상으로 (가장 위험)
        else:
            tn += 1          # 정상을 정상으로
    total = tp + fp + fn + tn
    return {
        "tp": tp, "fp": fp, "fn": fn, "tn": tn,
        "recall": tp / (tp + fn) if tp + fn else 0.0,             # TP / (TP + FN)
        "accuracy": (tp + tn) / total if total else 0.0,          # (TP + TN) / 전체
        "precision": tp / (tp + fp) if tp + fp else 0.0,          # TP / (TP + FP)
    }


def load_dataset(root: Path) -> list[tuple[Path, int]]:
    items = []
    for folder, label in (("NORMAL", 0), ("PNEUMONIA", 1)):
        directory = root / folder
        if not directory.is_dir():
            sys.exit(f"폴더가 없어요: {directory}  (테스트폴더 안에 NORMAL, PNEUMONIA 폴더가 있어야 해요)")
        items += [(p, label) for p in sorted(directory.iterdir()) if p.suffix.lower() in IMAGE_EXTENSIONS]
    return items


def main() -> None:
    parser = argparse.ArgumentParser(description="폐렴 예측 모델 평가 (Recall, Accuracy)")
    parser.add_argument("data_dir", type=Path, help="NORMAL, PNEUMONIA 폴더가 들어 있는 테스트 폴더")
    parser.add_argument("--thresholds", type=float, nargs="+", default=[0.3, 0.4, 0.5, 0.6, 0.7])
    args = parser.parse_args()

    import torch
    from PIL import Image

    from worker.model import MODEL_VERSION, PNEUMONIA_INDEX, TRANSFORM, get_predictor

    dataset = load_dataset(args.data_dir)
    model = get_predictor().model
    labels, probabilities = [], []
    start = time.perf_counter()
    with torch.inference_mode():
        for path, label in dataset:
            with Image.open(path) as image:
                x = TRANSFORM(image.convert("L")).unsqueeze(0)
            probability = float(torch.softmax(model(x), dim=1)[0, PNEUMONIA_INDEX])
            labels.append(label)
            probabilities.append(probability)
    seconds = time.perf_counter() - start

    normal = labels.count(0)
    print(f"모델: {MODEL_VERSION}")
    print(f"데이터: 정상 {normal}장, 폐렴 {len(labels) - normal}장, 합계 {len(labels)}장")
    print(f"한 장 평균 예측 시간: {seconds / max(len(labels), 1) * 1000:.1f}ms\n")
    print("| 기준값 | TP | FP | FN | TN | Recall | Accuracy | Precision | 목표 충족 |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for threshold in args.thresholds:
        m = confusion(labels, probabilities, threshold)
        ok = "✔️" if m["recall"] >= RECALL_GOAL and m["accuracy"] >= ACCURACY_GOAL else "✖"
        print(f"| {threshold} | {m['tp']} | {m['fp']} | {m['fn']} | {m['tn']} | "
                f"{m['recall']:.3f} | {m['accuracy']:.3f} | {m['precision']:.3f} | {ok} |")
    print("\n위 표를 docs/7일차_폐렴예측_API_설계.md 의 팀원5 구역에 붙여 넣어 주세요.")


if __name__ == "__main__":
    main()
