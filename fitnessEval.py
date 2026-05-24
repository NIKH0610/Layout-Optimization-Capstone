import json
import numpy as np
def fitnessEval(jsonInput):
    # { puzzle : [], length : l, width : w }
    # print(jsonInput)
    obj = json.loads(jsonInput)
    pieces = obj['puzzle']
    l = obj['length']
    w = obj['width']
    pillars = obj['pillars']

    #print(pieces, l, w)
    if len(pieces) == 0 or l == None or l == 0 or w == None or w == 0:
        return json.dumps({'fitness': 'input error'})
    # frame = [[1 for _ in range(l)] for _ in range(w)]
    pieces.sort(key=lambda x:x[4][0])
    count = 0
    unrest = 0
    for p in pieces:
        diff = []   #add penalty for distance between units
        overlap = []    #add penalty for overlapping units
        PillarErr = []    #add penalty if distance between adjacent blocks is < 1m vertically and <2m horizontally
        for p2 in pieces:
            if(p==p2):
              diff.append(0)
              overlap.append(0)
            else:
                diff.append(abs((p[0]-p2[0])*(p[1]-p2[1])))
                if (abs(p[0]-p2[0]) < p[2]+1) and (abs(p[1]-p2[1]) < p[3]+1):
                    overlap.append((((abs(p[0]-p2[0])+1)*(abs(p[1]-p2[1]))+1)/(p[2]*p[3]))*100) # penalty for overlapping based on normalised overlap
        if((p[0]+p[2])>l or (p[1]+p[3])>w):
            # print(p[4][0],"is outside")
            unrest += ((p[0]+p[2])*(p[1]+p[3]))   #added error of boxes out of bounds 
        index = p[4][1:]
        diff = np.array(diff)*np.array(index) #find distance penatly based on dependency matrix
        unrest += np.sum(diff)
        unrest += np.sum(overlap)

        for pilar in pillars:
          boundary_x = pilar[0]
          boundary_y = pilar[1]
          if((p[0]<=boundary_x) and ((p[0]+p[2])>=boundary_x) and (p[1]<=boundary_y) and ((p[1]+p[3])>=boundary_y)):
            x_err = min(abs(p[0]-pilar[0]),abs(p[0]+p[2]-pilar[0]))
            if(x_err == 0):
              x_err = 1
            y_err = min(abs(p[1]-pilar[1]),abs(p[1]+p[3]-pilar[1]))
            if(y_err == 0):
              y_err = 1
            PillarErr.append((x_err)*(y_err))
            # print("overlap with err ",((x_err)*(y_err)),"\n")
            # print("With Pillars ",pilar[0]," ",pilar[1],"\n")
        unrest += np.sum(PillarErr)
#         print("unrest on ",p[4][0]," from ",p2[4][0],unrest);
        # count += 1
        # for j in range(p[1], p[1] + int(p[3])):
        #     for i in range(p[0], p[0] + int(p[2])):
        #         if i < l and j < w:
        #             frame[j][i] = 0

    # free_space = 0

    # frame = frame[::-1]

    # for i in frame:
    #     for k in i:
    #         free_space += k

# fitness = freespace / (l * w)
    # print("{} Freespace".format(free_space))
    # print("{} Other error".format(unrest))
    # return json.dumps({'fitness': (free_space/(l*w) * 100)+unrest})
    return json.dumps({'fitness': float(unrest)})
    # return free_space