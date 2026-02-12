from functools import wraps
import traceback

class Donbroke:    
    def __call__(self, func=None, *, max_attempts=3):
        """Permite usar como decorator com ou sem parâmetros"""
        
        # Se func é None, significa que foi chamado com parâmetros: @don(observe=True)
        if func is None:
            def decorator(f):
                return self._create_wrapper(f, max_attempts=max_attempts)
            return decorator
        
        # Se func não é None, foi chamado sem parâmetros: @don
        return self._create_wrapper(func, max_attempts=max_attempts)
    
    def _validate(self, func) -> tuple[bool, any]:
        try:
            result = func()
            if result:
                return True, result
            else:
                return False, "The code executed but returned empty or unexpected result"
        except Exception:
            return False, traceback.format_exc()
    
    def _create_wrapper(self, func, max_attempts:int=3):
        """Cria o wrapper com as opções especificadas"""
        @wraps(func)
        def wrapper(*args, **kwargs):
            
            print(f"🔧 Executando: {func.__name__}")


            for _ in range(max_attempts):
                is_valid, message = self._validate(lambda: func(*args, **kwargs))
                if is_valid:
                    break
                else:
                    print(f"❌ Validação falhou: {message}. Tentando novamente...")
                    # Implementar aqui o fix
            else:
                print(f"⚠️ Todas as tentativas falharam para {func.__name__}.")
                return None

            print(f"🏁 Finalizado: {func.__name__}")
            
            return message
        
        return wrapper