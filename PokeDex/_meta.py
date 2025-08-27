class PkmnMeta(type):
    def __new__(cls, name, bases, namespace):
        return super().__new__(name, bases, namespace)
