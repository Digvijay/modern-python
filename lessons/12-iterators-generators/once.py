counts = [3, 2, 5]
from_list = [count * 2 for count in counts]
from_generator = (count * 2 for count in counts)

print("list:     ", sum(from_list), sum(from_list), max(from_list, default="nothing"))
print("generator:", sum(from_generator), sum(from_generator), max(from_generator, default="nothing"))

birds = (bird for bird in ["robin", "wren", "owl"])
print("robin?", "robin" in birds)
print("robin?", "robin" in birds)
print("owl?  ", "owl" in birds)
