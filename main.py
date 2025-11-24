from typing import Dict, Set, List, Optional
import collections

class User:
    def __init__(self, user_id: int, name: str):
        self.id = user_id
        self.name = name
        self.friends: Set[int] = set()

    def __repr__(self):
        return f"{self.name} (ID={self.id})"


class SocialGraph:
    def __init__(self):
        self.users: Dict[int, User] = {}
        self.name_to_id: Dict[str, int] = {}
        self.next_id: int = 1

    # -----------------------
    # Helpers de exibição/log
    # -----------------------
    def _format_user(self, uid: int) -> str:
        user = self.users.get(uid)
        return f"{user.name} (ID={uid})" if user else f"(ID={uid})"

    def _log(self, message: str):
        print(message)

    # -----------------------
    # CRUD de usuários
    # -----------------------
    def add_user(self, name: str) -> User:
        name = name.strip()
        if not name:
            raise ValueError("Nome inválido.")
        if name in self.name_to_id:
            user = self.users[self.name_to_id[name]]
            self._log(f"Usuário já existente: {self._format_user(user.id)}")
            return user

        uid = self.next_id
        self.next_id += 1

        new_user = User(uid, name)
        self.users[uid] = new_user
        self.name_to_id[name] = uid

        self._log(f"Usuário criado: {self._format_user(uid)}")
        return new_user

    def find_user_by_name(self, name: str) -> Optional[User]:
        uid = self.name_to_id.get(name)
        return self.users.get(uid) if uid else None

    def find_user_by_id(self, uid: int) -> Optional[User]:
        return self.users.get(uid)

    # -----------------------
    # Conexões
    # -----------------------
    def add_connection(self, id1: int, id2: int):
        if id1 == id2:
            self._log("Não é possível conectar um usuário a ele mesmo.")
            return

        u1 = self.users.get(id1)
        u2 = self.users.get(id2)

        if not u1 or not u2:
            self._log("Um ou ambos os IDs não existem.")
            return

        if id2 in u1.friends:
            self._log(f"Conexão já existe entre {self._format_user(id1)} e {self._format_user(id2)}")
            return

        u1.friends.add(id2)
        u2.friends.add(id1)
        self._log(f"Conexão criada: {self._format_user(id1)} ↔ {self._format_user(id2)}")

    # -----------------------
    # BFS com log mais claro
    # -----------------------
    def bfs_with_log(self, start_id: int, target_id: Optional[int] = None):
        if start_id not in self.users:
            self._log("Usuário de início não existe.")
            return

        visited = set()
        parent: Dict[int, Optional[int]] = {}
        queue = collections.deque()

        queue.append(start_id)
        visited.add(start_id)
        parent[start_id] = None

        self._log(f"\nIniciando BFS a partir de {self._format_user(start_id)}")

        while queue:
            queue_repr = ", ".join(self._format_user(x) for x in queue)
            self._log(f"\nFILA ATUAL: {queue_repr}")
            self._log(f"→ Próximo a visitar: {self._format_user(queue[0])}")

            current = queue.popleft()
            self._log(f"\nVisitando {self._format_user(current)}")

            if current == target_id:
                self._log(f"\nAlvo encontrado: {self._format_user(current)}")
                break

            for neighbor in sorted(self.users[current].friends):
                if neighbor not in visited:
                    visited.add(neighbor)
                    parent[neighbor] = current
                    queue.append(neighbor)
                    self._log(f"    Adicionando à fila: {self._format_user(neighbor)}")

        # reconstrução do caminho
        if target_id is not None:
            if target_id not in parent:
                self._log(f"\nNão existe caminho até {self._format_user(target_id)}.")
                return

            path = []
            cur = target_id
            while cur is not None:
                path.append(cur)
                cur = parent[cur]
            path.reverse()

            path_repr = " → ".join(self._format_user(x) for x in path)
            self._log(f"\nCaminho encontrado: {path_repr}")

    # -----------------------
    # Exibição
    # -----------------------
    def show_friends(self, uid: int):
        user = self.users.get(uid)
        if not user:
            self._log("Usuário não encontrado.")
            return

        self._log(f"\nAmigos de {self._format_user(uid)}:")
        if not user.friends:
            self._log("(nenhum)")
            return
        
        for f in sorted(user.friends):
            self._log(f" - {self._format_user(f)}")

    def list_users_alpha(self):
        ordered = sorted(self.users.values(), key=lambda u: u.name.lower())
        self._log("\n=== Usuários em ordem alfabética ===")
        for u in ordered:
            self._log(f"- {u.name} (ID={u.id})")
        self._log("===================================")

    def show_graph(self):
        self._log("\n=== Lista de adjacência ===")
        for uid in sorted(self.users):
            friends = ", ".join(self._format_user(f) for f in sorted(self.users[uid].friends))
            friends = friends if friends else "(nenhum)"
            self._log(f"{self._format_user(uid)}: {friends}")
        self._log("===================================")


# -----------------------
# MENU
# -----------------------
def mostrar_menu():
    print("\n===== MENU =====")
    print("1 - Criar usuário")
    print("2 - Criar conexão")
    print("3 - Mostrar amigos")
    print("4 - Listar usuários (A-Z)")
    print("5 - BFS com log")
    print("6 - Mostrar grafo (lista de adjacência)")
    print("0 - Sair")
    return input("Escolha uma opção: ")


def main():
    graph = SocialGraph()

    # Dados iniciais para demonstração
    for nome in ["João", "Maria", "Carlos", "Ana", "Beatriz", "Diego"]:
        graph.add_user(nome)

    graph.add_connection(1, 2)
    graph.add_connection(1, 3)
    graph.add_connection(2, 4)
    graph.add_connection(3, 5)
    graph.add_connection(5, 6)

    print("\nRede social inicial carregada.")

    while True:
        op = mostrar_menu()

        if op == "1":
            nome = input("Nome: ")
            graph.add_user(nome)

        elif op == "2":
            try:
                a = int(input("ID 1: "))
                b = int(input("ID 2: "))
            except ValueError:
                print("IDs inválidos.")
                continue
            graph.add_connection(a, b)

        elif op == "3":
            try:
                uid = int(input("ID do usuário: "))
            except ValueError:
                print("ID inválido.")
                continue
            graph.show_friends(uid)

        elif op == "4":
            graph.list_users_alpha()

        elif op == "5":
            try:
                start = int(input("ID inicial: "))
                target_input = input("ID alvo (opcional): ").strip()
                target = int(target_input) if target_input else None
            except ValueError:
                print("ID inválido.")
                continue
            graph.bfs_with_log(start, target)

        elif op == "6":
            graph.show_graph()

        elif op == "0":
            print("Encerrando...")
            break

        else:
            print("Opção inválida!")


if __name__ == "__main__":
    main()
