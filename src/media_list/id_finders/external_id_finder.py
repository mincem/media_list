class ExternalIDFinder:
    def __init__(self, title):
        self.title = title

    @classmethod
    def for_item(cls, item):
        subclass_for_item = next((subclass for subclass in cls.__subclasses__() if subclass.accepts(item)), None)
        if subclass_for_item is None:
            raise TypeError(f"No {cls.__name__} subclass accepts {type(item).__name__} items")
        return subclass_for_item(item.title)

    @classmethod
    def accepts(cls, item):
        raise NotImplementedError

    def get_id(self):
        raise NotImplementedError
