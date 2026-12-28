from math import floor
import random
import asyncio
import pygame, sys
from pygame.locals import *


import sys, platform

if sys.platform == "emscripten":
    screen = pygame.display.set_mode((800, 600))
    #platform.window.canvas.style.imageRendering = "pixelated"
else:
    screen = pygame.display.set_mode((800, 600), pygame.SCALED)
    




#To do:
# rename variables, do documentation.
# Add side block



#Game board is a list of list of booleans. There are 20 lists (each corresponding to a row)
# and 10 booleans in each (one for each column). To access, should be game_board[y][x].
# A false means there is nothing in that box and it should be white.

#I refer to square/box as the individual boxes on a grid and "block" as the 4 square shape that's moving.

class Tetris:

    def __init__(self):
        """
        Initiates Tetris game.
        """

        #Defines variables
        self.current_block = False #Usually a Block object, false represents lack of Block.
        self.since_moving = 0 #Ticks since moving
        self.paused = False #Represents if the game is paused
        self.testing = False #Represents if the game is in testing mode.
        self.gameover = False #Represents if the game is over.

        #Defines constants
        self.black = (0, 0, 0)
        self.white = (255, 255, 255)
        self.grey = (169, 169, 169)
        self.xnum_box = 10 #Number of boxes in the grid horizontally
        self.ynum_box = 20 #Number of boxes in the grid vertically
        self.box_size = 40 #Box size

        self.width = floor(self.xnum_box * self.box_size) #Width of grid total
        self.height = floor(self.ynum_box * self.box_size) #Height of grid total

        self.game_board = []
        for a in range(self.ynum_box):
            self.game_board.append([False] * self.xnum_box)
        #Sets up game board with the required number of boxes.

        self.window = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption('Tetris')
        #Creates the window of the game.

    def draw_board(self):
        """
        Draws game onto board.
        :return: None
        """

        self.window.fill(self.white) #Fills board with white
        self.draw_colors() #Iterates through each box and adds corresponding color

        #Draws grid lines
        for x in range(self.xnum_box - 1):
            pygame.draw.line(self.window, self.black, ((x + 1) * self.box_size, 0),
                             ((x + 1) * self.box_size, self.height), 1)
        for y in range(self.ynum_box - 1):
            pygame.draw.line(self.window, self.black, (0, ((y + 1) * self.box_size)),
                             (self.width, (y + 1) * self.box_size), 1)

        #Draws pause label in center of screen
        if self.paused or self.gameover:
            pause_size = self.box_size * 4
            dist = (self.width - pause_size) / 2
            pygame.draw.rect(self.window, self.grey, (dist, dist, pause_size, pause_size))
            font = pygame.font.SysFont(None, 24)
            if self.paused:
                img = font.render('Paused', True, self.black)
                self.window.blit(img, (dist + pause_size / 3, dist + pause_size / 2))
            else:
                img = font.render('Game over', True, self.black)
                self.window.blit(img, (dist + (pause_size / 4), dist + pause_size / 2))


        #Updates display
        pygame.display.update()

    def draw_colors(self):
        """
        Draws each square onto the board.
        :return: None
        """

        #Iterates through each square in the board and draws the corresponding color.
        for y in range(self.ynum_box):
            for x in range(self.xnum_box):
                color = self.white
                if self.game_board[y][x]:
                    color = self.black
                draw_block(self.window, self.box_size, color, (x, y))

        #If we have a moving block, it draws the block as well.
        if not (self.current_block == False):
            self.current_block.draw_block(self.window)

    def can_move(self):
        """
        Checks if the block can move (if the game is not paused and there is a current block).
        :return: Boolean representing if the block can move.
        """
        return (not self.paused) and (not self.current_block == False) and (not self.gameover)


    def on_mouse_click(self, pos):
        """
        Flips the square clicked by the mouse if the game is in testing mode.
        :param pos: position of the mouse.
        :return: None
        """

        if self.testing:
            y = floor(pos[1] / self.box_size)
            x = floor(pos[0] / self.box_size)
            self.game_board[y][x] = not self.game_board[y][x]

    def on_tick(self):
        """
        Advances the game. Runs on every tick
        :return: None
        """
        if self.current_block == False:
            self.current_block = Block((5, 0), random.randint(0, 6))
            #Creates a current block if needed
        elif self.since_moving == 15:
            self.move_down()
            self.since_moving = 0
            #If it's been 15 ticks since the block next moved, it moves the block down and resets the counter.
        else:
            self.since_moving = self.since_moving + 1
            #If it's been less than 15 ticks, it advances the counter.

    def clear_row(self):
        """
        Attempts to clear a row if all squares in the row are black.
        :return: None
        """
        to_remove = [] #List of rows to remove.
        for x in range(len(self.game_board)):
            all_black = True #Boolean representing if all squares in the row thus far have been black.
            for square in self.game_board[x]:
                all_black = all_black and square
                #If all_black is still True at the end, then the row is filled.
            if all_black:
                to_remove.append(x)
                #Adds the row number to the list of rows to remove.
        for x in to_remove:
            self.game_board.pop(x) #Removes the row from the game board
            self.game_board.insert(0, [False] * self.xnum_box) #Inserts a new, empty row at the top.

    def rotate(self):
        """
        Rotates the current block if the game is running.
        :return: None
        """
        if self.can_move():
            self.current_block.rotate(self.game_board)
    def move_left(self):
        """
        Moves the current block left if the game is running.
        :return: None
        """
        if self.can_move():
            self.current_block.move_left(self.game_board)
    def move_right(self):
        """
        Moves the current block right if the game is running.
        :return: None
        """
        if self.can_move():
            self.current_block.move_right(self.game_board)
    def move_down(self):
        """
        Attempts to move the current block down. If unable, combines it into the board and removes the current block.
        :return: None
        """
        if (self.can_move() and
                not self.current_block.move_down(self.game_board)):
            #running current_block.move_down moves the block down automatically if there is space.
            #current_block.move_down returns false if the block was unable to move down.
            #In that situation, the if statement is true, and we reset the current block.
            self.current_block.add_to_board(self.game_board)
            self.check_game_over()
            self.clear_row()
            self.current_block = False
    def check_game_over(self):
        """
        Checks if the game is over
        :return: None
        """
        contains_black = False
        for square in self.game_board[0]:
            contains_black = contains_black or square
        if contains_black:
            self.gameover = True
    def all_down(self):
        """
        Moves the current block downwards until it hits something and combines into the board.
        :return: None
        """
        if(self.can_move()):
            while not (self.current_block == False):
                self.move_down()

    def flip_pause(self):
        """
        Flips whether the game is paused.
        :return: None
        """
        self.paused = not self.paused

    def flip_testing(self):
        """
        Flips whether the game is in testing mode (where clicking with a mouse will flip a square).
        :return: None
        """
        self.testing = not self.testing
    def reset(self):
        """
        Resets the board by making all squares white and clearing the current block.
        :return: None
        """
        self.game_board = []
        for a in range(self.ynum_box):
            self.game_board.append([False] * self.xnum_box)
        self.current_block = False
        self.gameover = False

def draw_block(wind, box_size, color, pos):
    """
    Draws a square according to the parameters.
    :param wind: Window to draw the square on.
    :param box_size: Size of the box (in pixels).
    :param color: Color to draw the square.
    :param pos: Position to draw the square at (in box coordinates, not pixel coordinates).
    :return: None
    """
    pygame.draw.rect(wind, color,
                     (pos[0] * box_size, pos[1] * box_size,
                      box_size, box_size))

class Block:
    """
    Represents a moving block in a Tetris game.
    """

    def __init__(self, pos, rand):
        """
        Initiates the block
        """

        self.pos = pos #Starting position of the block center.
        self.connections = []
        #List of squares connected to the block center. Treats the block center as (0,0), so a square directly below
        #would be listed as (0, -1).

        self.add_connections(rand)
        #Adds connections corresponding to one of the 10 block shapes.

        #Defines constants.
        self.black = (0, 0, 0)
        self.box_size = 40
        self.xnum_box = 10 #Number of squares horizontally (used to calculate movement limits)
        self.ynum_box = 20 #Number of squares vertically (used to calculate movement limits)


    def add_connections(self, rand):
        """
        Generates a block shape for this block by adding to the connections list.
        :param rand: Random number generator.
        :return: None
        """
        if rand == 0:  # Long brick
            self.connections.append((0, 1))
            self.connections.append((0, 2))
            self.connections.append((0, -1))
        elif rand == 1:  # Square
            self.connections.append((-1, 0))
            self.connections.append((-1, -1))
            self.connections.append((0, -1))
        elif rand == 2: #L
            self.connections.append((0, 1))
            self.connections.append((1, -1))
            self.connections.append((0, -1))
        elif rand == 3: #other L
            self.connections.append((0, 1))
            self.connections.append((-1, -1))
            self.connections.append((0, -1))
        elif rand == 4: #Squiggly bit
            self.connections.append((0, 1))
            self.connections.append((-1, 0))
            self.connections.append((-1, -1))
        elif rand == 5:  #other squiggly bit
            self.connections.append((0, 1))
            self.connections.append((1, 0))
            self.connections.append((1, -1))
        elif rand == 6: #T shape
            self.connections.append((0, 1))
            self.connections.append((1, 0))
            self.connections.append((-1, 0))


    def draw_block(self, wind):
        """
        Draws this block in the window provided.
        :param wind: Window to draw the block on.
        :return: None
        """
        draw_block(wind, self.box_size, self.black, self.pos)
        for p in self.connections:
            draw_block(wind, self.box_size, self.black, (self.pos[0] + p[0], self.pos[1] + p[1]))

    def move_down(self, board):
        """
        Attempts to move this block down.
        :param board: Game board the block is on. Block cannot overlap with any taken squares.
        :return: Boolean that is true if the movement was successful and false if not.
        """
        new_pos = (self.pos[0], self.pos[1] + 1)
        if not self.test_collisions(new_pos, board):
            #Goes down if there's no collisions in the new position.
            self.pos = new_pos
            return True
        else:
            #Returns false if there are collisions.
            return False

    def move_left(self, board):
        """
        Attempts to move this block to the left.
        :param board: Game board the block is on. Block cannot overlap with any taken squares.
        :return: None
        """
        new_pos = (self.pos[0] - 1, self.pos[1])
        if not self.test_collisions(new_pos, board):
            self.pos = new_pos
            #Moves the block if no collisions are detected.

    def move_right(self, board):
        """
        Attempts to move this block to the right.
        :param board: Game board the block is on. Block cannot overlap with any taken squares.
        :return: None
        """
        new_pos = (self.pos[0] + 1, self.pos[1])
        if not self.test_collisions(new_pos, board):
            self.pos = new_pos
            # Moves the block if no collisions are detected.



    def test_collisions(self, new_pos, board):
        """
        Checks if there are collisions if this block is in a different position.
        :param new_pos: New position of this block.
        :param board: Game board the block is on.
        :return: Boolean representing if there are collisions (false if no collisions).
        """

        squares = self.connections.copy()
        squares.append((0,0))
        #Creates list of squares to iterate over (includes the center (0,0) and all connections).
        collision = False

        for s in squares:
            test = (s[0] + new_pos[0], s[1] + new_pos[1]) #Adds the position to each square.
            if test[0] == -1 or test[0] == self.xnum_box or test[1] == self.ynum_box:
                collision = True
                #Checks if the block would go beyond board limits.
            else:
                collision = collision or board[test[1]][test[0]]
                #Checks if the square is on an already occupied square.
        return collision

    def rotate(self, board):
        """
        Attempts to rotate the block.
        :param board: Game board the block is on. Block cannot overlap with any taken squares.
        :return: None
        """

        new_connections = [] #What connections would look like after rotation.
        for c in self.connections:
            new_connections.append((c[1], -c[0]))
            #Flips each connection to their rotated value.

        if not self.test_collisions_rotate(new_connections, board):
            self.connections = new_connections
            #Sets the connections to be rotated as long as no collisions happened.

    def test_collisions_rotate(self, new_connections, board):
        """
        Checks if there are collisions if this block has different connections.
        :param new_connections: New connections of the block.
        :param board: Game board the block is on.
        :return: Boolean representing if there are collisions (false if no collisions).
        """
        squares = new_connections.copy()
        squares.append((0,0))
        collision = False
        for s in squares:
            test = (s[0] + self.pos[0], s[1] + self.pos[1])
            if test[0] == -1 or test[0] == self.xnum_box or test[1] == self.ynum_box:
                collision = True
            else:
                collision = collision or board[test[1]][test[0]]
        return collision


    def add_to_board(self, board):
        """
        Adds each square the block is on to the game board.
        :param board: Game board to be modified.
        :return: None
        """
        squares = self.connections.copy()
        squares.append((0,0))
        for s in squares:
            temp = (s[0] + self.pos[0], s[1] + self.pos[1])
            board[temp[1]][temp[0]] = True


async def main():
    """
    Runs Tetris game
    :return: None
    """
    pygame.init()
    tetris_game = Tetris()

    fps = 30  # frames per second setting
    fps_clock = pygame.time.Clock()

    while True:
        for event in pygame.event.get():
            if event.type == QUIT:
                #Ends game if quit.
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                #Runs if mouse is clicked (no effect unless in testing mode).
                pos = pygame.mouse.get_pos()
                tetris_game.on_mouse_click(pos)
            elif event.type == pygame.KEYDOWN:
                #Runs if key is pressed.
                if event.key == pygame.K_UP:
                    #Rotates if up arrow key is pressed.
                    tetris_game.rotate()
                if event.key == pygame.K_LEFT:
                    #Moves left if left arrow key is pressed.
                    tetris_game.move_left()
                if event.key == pygame.K_RIGHT:
                    #Moves right if right arrow key is pressed.
                    tetris_game.move_right()
                if event.key == pygame.K_DOWN:
                    #moves down if down arrow key is pressed.
                    tetris_game.move_down()
                if event.key == pygame.K_SPACE:
                    #Moves all the way down if space is pressed.
                    tetris_game.all_down()
                if event.key == pygame.K_p:
                    #Pauses game if p is pressed.
                    tetris_game.flip_pause()
                #if event.key == pygame.K_t:
                    #tetris_game.flip_testing()
                #Disabled testing option.
                if event.key == pygame.K_r:
                    #Resets game if r is pressed.
                    tetris_game.reset()
        tetris_game.draw_board() #Draws updated game on window.
        tetris_game.on_tick() #Advances game a tick forward.
        fps_clock.tick(fps)
        pygame.display.update() #Updates display.
        await asyncio.sleep(0)


#Runs the game
if __name__ == "__main__":
    asyncio.run(main())
