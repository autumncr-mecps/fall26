let s = [
    [-23.5,     -19,        -20.5], 
    [-21.7,     -21.7,      -16.4], 
    [-20.5,     -24,        -9.5], 
    [-21.7,     -21.7,      -20.5],
    [-19,       -23.5,      -16.5],
    [-16.5,     -25,        -9.5],
    [-20.5,     -24,        -21.7],
    [-16.5,     -25,        -19],
    [-9.5,      -26.5,      -16.5]
]
let t = [-22.5, -23, -14.5]

let min = 100
let idx = -1;
for (let i = 0; i < s.length; i++) {
    temp = Math.sqrt(Math.exp(t[0] - s[i][0], 2) + Math.exp(t[0] - s[i][1], 2) + Math.exp(t[0] - s[i][2], 2));
    console.log(temp)
    if (temp < min) {
        min = temp;
        idx = i;
    }
}
console.log(idx);
