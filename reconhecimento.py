"""Reconhecimento visual local, sem gravar capturas de tela em disco."""
import cv2
import numpy as np

def locate_unique(screen, reference, threshold=0.96):
    """Return center and score; reject absent or ambiguous targets."""
    image = np.asarray(screen.convert("RGB"))
    template = np.asarray(reference.convert("RGB"))
    h, w = template.shape[:2]
    if h > image.shape[0] or w > image.shape[1] or min(h,w)<8:
        raise ValueError("Dimensão da referência inválida.")
    if float(np.std(template.astype(float), axis=(0,1)).max()) < 5:
        raise ValueError("Referência sem contraste.")
    scores = cv2.matchTemplate(image, template, cv2.TM_CCOEFF_NORMED)
    _, best, _, (x,y) = cv2.minMaxLoc(scores)
    if best < threshold:
        raise ValueError(f"Alvo não localizado ({best:.3f}).")
    scores[max(0,y-h+1):y+h,max(0,x-w+1):x+w] = -1
    if float(scores.max()) >= threshold:
        raise ValueError("Mais de um alvo compatível.")
    return (x+w//2,y+h//2), float(best)
