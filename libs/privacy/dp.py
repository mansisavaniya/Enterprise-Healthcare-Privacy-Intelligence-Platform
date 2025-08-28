
import math, random
from dataclasses import dataclass

def laplace_noise(scale: float) -> float:
    u = random.random() - 0.5
    return -scale * (1 if u < 0 else -1) * math.log(1 - 2*abs(u))

@dataclass
class PrivacyBudget:
    epsilon: float
    delta: float = 1e-6
    def spend(self, eps: float) -> bool:
        if eps <= 0:
            return True
        if self.epsilon - eps < 0:
            return False
        self.epsilon -= eps
        return True
