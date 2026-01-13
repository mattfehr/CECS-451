from board import Board
import time
import random

if __name__ == "__main__":
    start_time = time.time()
    STATES = 8
    solution_score, solution_encoding = float("inf"), ""

    #generate the initial 8 boards and their encodings
    states = [Board(5) for _ in range(STATES)]
    encodings = [board.encode() for board in states]
    #print(encodings)

    #1000 generations
    for _ in range(1000):

        #get probabilities for each state and select 4 survivors
        scores = [board.get_fitness() for board in states]
        #max_score = max(scores)
        probs = [1 / (score + 1) for score in scores]     #cant just take proportion of score/sum because lower score is better not higher
        survivors = random.choices(population=encodings, k=4, weights=probs)
        #print(survivors)
        
        #crossover
        offsprings = []
        for _ in range(len(survivors) // 2):
            p1, p2 = random.sample(population=survivors, k=2)
            split = random.randint(1, len(p1) - 1)      #select an random split point
            #create the two children from that split (reverse of eachother)
            child1 = p1[:split] + p2[split:]
            child2 = p2[:split] + p1[split:]    
            offsprings += [child1, child2]
        #print(offsprings)

        #mutation
        mutation_chance = 1/len(encodings)  #inverse to total population size
        mutated = []
        for offspring in offsprings:
            mutated_offspring = ""
            for i in range(len(offspring)):
                if random.random() <= mutation_chance:
                    mutated_offspring += str(random.randint(0, 4))
                else:
                    mutated_offspring += offspring[i]
            mutated.append(mutated_offspring)
        #print(mutated)

        #get best mutation
        test = Board(5)
        curr_best_score, curr_best_encoding = float("inf"), ""
        for i in range(len(mutated)):
            test.decode(mutated[i])
            score = test.get_fitness()
            if score < curr_best_score:
                curr_best_score = score
                curr_best_encoding = mutated[i]
        #print(curr_best_encoding, curr_best_score)

        #compare to best global
        if curr_best_score < solution_score:
            solution_score = curr_best_score
            solution_encoding = curr_best_encoding

        #stop if result found early
        if solution_score == 0:
            break

        #make mutations the new parents
        scores = mutated[::]

    #print final result
    test.decode(solution_encoding)
    end_time = time.time()
    print(f"Running time: {(end_time-start_time)*1000}ms")
    test.print_map()
