from todotoday.args import build_parser
from todotoday.objects.lists import List
from todotoday.objects.items import Item

def main():
    parser = build_parser()


    testlist = List("Test List!")
    testlist.print_list_content()
    todo_item = Item(name="test", content="test content")
    testlist.add_item(todo_item)
    testlist.print_list_content()
    todo_item.edit_item(update="Update")
    testlist.print_list_content()

