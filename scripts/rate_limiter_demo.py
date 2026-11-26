"""Simulação didática de controle de taxa (rate limiting) para login.

Utiliza apenas os módulos da biblioteca padrão `time` e `collections` para
demonstrar o bloqueio temporário de um usuário após 3 tentativas incorretas
consecutivas.
"""

from collections import defaultdict, deque
import time


class LoginRateLimiter:
    """Simula um sistema de autenticação com bloqueio após falhas consecutivas."""

    def __init__(
        self,
        users: dict[str, str],
        max_consecutive_failures: int = 3,
        lockout_seconds: float = 5.0,
    ) -> None:
        self._users = users
        self.max_consecutive_failures = max_consecutive_failures
        self.lockout_seconds = lockout_seconds
        self._consecutive_failures: defaultdict[str, int] = defaultdict(int)
        self._locked_until: dict[str, float] = {}
        self._audit_log: deque[tuple[float, str, str]] = deque(maxlen=50)

    def _record_event(self, username: str, status: str) -> None:
        self._audit_log.append((time.time(), username, status))

    def is_locked(self, username: str) -> tuple[bool, float]:
        """Retorna se o usuário está bloqueado e o tempo restante em segundos."""
        unlock_at = self._locked_until.get(username, 0.0)
        remaining = unlock_at - time.monotonic()
        if remaining > 0:
            return True, remaining
        if username in self._locked_until:
            del self._locked_until[username]
            self._consecutive_failures[username] = 0
        return False, 0.0

    def attempt_login(self, username: str, password: str) -> tuple[bool, str]:
        """Processa uma tentativa de login e aplica bloqueio após falhas seguidas."""
        locked, remaining = self.is_locked(username)
        if locked:
            msg = (
                f"[BLOQUEADO] Acesso negado para '{username}'. "
                f"Tente novamente em {remaining:.1f}s."
            )
            self._record_event(username, "BLOCKED")
            return False, msg

        expected_password = self._users.get(username)
        if expected_password is not None and password == expected_password:
            self._consecutive_failures[username] = 0
            self._record_event(username, "SUCCESS")
            return True, f"[SUCESSO] Login autorizado para '{username}'."

        self._consecutive_failures[username] += 1
        failures = self._consecutive_failures[username]

        if failures >= self.max_consecutive_failures:
            self._locked_until[username] = time.monotonic() + self.lockout_seconds
            self._record_event(username, "LOCKED_OUT")
            msg = (
                f"[FALHA {failures}/{self.max_consecutive_failures}] "
                f"Credenciais inválidas para '{username}'. "
                f"Conta bloqueada por {self.lockout_seconds:.0f}s."
            )
            return False, msg

        self._record_event(username, "FAILED")
        remaining_tries = self.max_consecutive_failures - failures
        msg = (
            f"[FALHA {failures}/{self.max_consecutive_failures}] "
            f"Credenciais inválidas para '{username}'. "
            f"Tentativas restantes antes do bloqueio: {remaining_tries}."
        )
        return False, msg

    def get_audit_log(self) -> list[tuple[float, str, str]]:
        """Retorna os eventos recentes registrados na fila de auditoria."""
        return list(self._audit_log)


def run_demo() -> None:
    """Executa uma demonstração completa do mecanismo de bloqueio."""
    # Credenciais fictícias apenas para simulação em memória
    demo_users = {
        "admin": "S3nh@Forte!2026#Admin",
        "operador": "Op3r@dor#Seguro99",
    }

    limiter = LoginRateLimiter(
        users=demo_users,
        max_consecutive_failures=3,
        lockout_seconds=3.0,
    )

    print("=== Demonstração de Rate Limiter de Login ===\n")

    attempts = [
        ("admin", "123456"),
        ("admin", "admin123"),
        ("admin", "senha2026"),
        ("admin", "S3nh@Forte!2026#Admin"),  # Bloqueada mesmo com senha correta
    ]

    for idx, (user, pwd) in enumerate(attempts, start=1):
        _, message = limiter.attempt_login(user, pwd)
        print(f"Tentativa {idx}: {message}")

    print("\nAguardando expiração do bloqueio (3 segundos)...")
    time.sleep(3.1)

    _, message = limiter.attempt_login("admin", "S3nh@Forte!2026#Admin")
    print(f"Tentativa pós-desbloqueio: {message}")

    print("\n=== Log de Auditoria Recente ===")
    for timestamp, user, status in limiter.get_audit_log():
        formatted_time = time.strftime("%H:%M:%S", time.localtime(timestamp))
        print(f"{formatted_time} | usuário={user:<10} | status={status}")


if __name__ == "__main__":
    run_demo()
