class Node:
    def __init__(self, data):
        self.data = data #Data will be data it is preety simple
        self.next = None #We want to keep the next node as None as we want to use this class for making new nodes only
        
class LinkedList:
    def __init__(self):
        self.head = None #Making a new linked list that means we want the Linked list to have no Head at first
        
    def append(self, data):
        new_node = Node(data)
        if self.head is None:
            self.head = new_node
            return
        last_node = self.head
        while last_node.next:
            last_node = last_node.next
        last_node.next = new_node
        
    def display(self):
        current = self.head
        while current:
            print(current.data, end= " -> ")
            current = current.next
        print("None")

my_list = LinkedList()
my_list.append(10)
my_list.append(20)
my_list.append(30)
my_list.append(40)
my_list.display()