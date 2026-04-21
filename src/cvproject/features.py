from __future__ import annotations

import cv2


def create_detector(name: str = "orb", max_features: int = 4000):
    detector_name = name.lower()
    if detector_name == "orb":
        return cv2.ORB_create(nfeatures=max_features)
    if detector_name == "sift":
        if not hasattr(cv2, "SIFT_create"):
            raise RuntimeError("This OpenCV build does not provide SIFT.")
        return cv2.SIFT_create(nfeatures=max_features)
    raise ValueError(f"Unsupported detector: {name}")


def detect_and_describe(
    image,
    detector_name: str = "orb",
    max_features: int = 4000,
    mask=None,
):
    detector = create_detector(detector_name, max_features=max_features)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    keypoints, descriptors = detector.detectAndCompute(gray, mask)
    if descriptors is None or len(keypoints) == 0:
        raise ValueError(f"No features found using detector={detector_name}.")
    return keypoints, descriptors


def match_descriptors(
    descriptors_a,
    descriptors_b,
    detector_name: str = "orb",
    ratio_test: float = 0.75,
):
    detector = detector_name.lower()
    norm = cv2.NORM_HAMMING if detector == "orb" else cv2.NORM_L2
    matcher = cv2.BFMatcher(normType=norm, crossCheck=False)
    raw_matches = matcher.knnMatch(descriptors_a, descriptors_b, k=2)

    filtered_matches = []
    for pair in raw_matches:
        if len(pair) < 2:
            continue
        best, second = pair
        if best.distance < ratio_test * second.distance:
            filtered_matches.append(best)

    filtered_matches.sort(key=lambda match: match.distance)
    if len(filtered_matches) >= 4:
        return filtered_matches

    # Fallback for narrow-overlap cases where ratio-test filtering is too strict.
    crosscheck_matcher = cv2.BFMatcher(normType=norm, crossCheck=True)
    filtered_matches = list(crosscheck_matcher.match(descriptors_a, descriptors_b))
    filtered_matches.sort(key=lambda match: match.distance)
    return filtered_matches
