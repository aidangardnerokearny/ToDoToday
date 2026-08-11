'''
The list objects contain individual elements
'''
class list:
    # create an empty list
    def __init__(self, name):
        self.name = name
        self.contents = []

    def print_list_content(self):
        print(self.contents[0].data)

    def add_item(self, item):
        self.contents.append(item)


class item:
    def __init__(self, **kwargs):
        self.data = kwargs


    def edit_item(self, **kwargs):
        self.data.update(kwargs)


def main():
    testlist = list("Test List!")
    todo_item = item(name="test", content="test content")
    print(todo_item.data)
    testlist.add_item(todo_item)
    testlist.print_list_content()
    todo_item.edit_item(update="Update")
    testlist.print_list_content()

