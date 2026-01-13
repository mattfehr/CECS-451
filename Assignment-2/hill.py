from board import Board
import time

if __name__ == "__main__":
    start_time = time.time()

    #consts and global solution
    ROWS, COLS = 5, 5
    RANDOM = 1000
    solution_score, solution_encoding = float("inf"), ""

    for _ in range(RANDOM):
        #initialize board with 5 random queens
        board = Board(5)

        #get fitness for each column in each row
        for r in range(ROWS):
            best_encoding, best_score = board.encode(), board.get_fitness()     #starting row score
            
            #clear current row and get queen starting spot
            for c in range(COLS):
                if board.get_map()[r][c] == 1:
                    starting_spot = c
                    board.flip(r,c)

            for c in range(COLS):
                #if its the starting queen position then skip
                if c == starting_spot:
                    continue
                
                #else get score with the queen in this column
                board.flip(r,c)
                curr_score = board.get_fitness()
                if curr_score < best_score:
                    best_score = curr_score
                    best_encoding = board.encode()
                board.flip(r,c)
            
            board.decode(best_encoding) #set board to best encoding for this row
        
        #compare to global solution
        if best_score < solution_score:
            solution_score = best_score
            solution_encoding = best_encoding

        #stop if result found early
        if solution_score == 0:
            break

    #get and print results
    board.decode(solution_encoding)
    end_time = time.time()
    print(f"Running time: {(end_time-start_time)*1000}ms")
    board.print_map()

        
