class Site:
    visits = 0
    birds = []

    def visit(self, bird):
        self.visits += 1
        self.birds += [bird]


north, south = Site(), Site()
north.visit("robin")
north.visit("wren")
print("north:", north.visits, north.birds)
print("south:", south.visits, south.birds)
print("on the north object:", vars(north))
print("on the south object:", vars(south))
print("one list for both:", north.birds is south.birds)
