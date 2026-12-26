% MiniZinc model for TDS 2026-09 GA8 Q4 — Instance FG-7FA9AFB047
include "globals.mzn";

int: num_jobs = 18;
int: num_lines = 6;

set of int: JOBS = 1..num_jobs;
set of int: LINES = 1..num_lines;

% Cost matrix: cost[j, m] for job J_j on line M_m
array[JOBS, LINES] of int: cost = [|
  13, 13,  9,  7,  7,  3 | % J1
   7, 12,  8, 12,  3, 12 | % J2
   7,  9,  1, 11, 12, 10 | % J3
  12, 11, 10, 10, 13,  1 | % J4
  13,  1,  7,  7,  8, 11 | % J5
  11, 10,  1, 10,  8, 11 | % J6
   7,  2, 13,  8,  8,  9 | % J7
  11, 10,  2,  1,  8, 11 | % J8
   8,  1,  9, 10, 13, 13 | % J9
   3,  8, 12, 12,  9, 11 | % J10
  12, 13, 12, 13,  1, 12 | % J11
   8,  9,  9,  1, 11,  7 | % J12
   3,  8,  9,  9, 13, 13 | % J13
   8, 12, 12,  1,  7, 10 | % J14
   9,  9, 11,  1, 11,  8 | % J15
  10, 13, 10,  1, 12, 10 | % J16
   3, 12, 13, 11, 12, 11 | % J17
  12, 12, 12,  7, 13,  3 | % J18
|];

% Decision variables: x[j] in 1..6 (assigned line M1..M6 for job J_j)
array[JOBS] of var LINES: x;

% Allowed lines per job
constraint x[1]  in {1, 3, 6};    % J1
constraint x[2]  in {1, 5};       % J2
constraint x[3]  in {1, 3, 6};    % J3
constraint x[4]  in {1, 4, 5, 6}; % J4
constraint x[5]  in {2, 5};       % J5
constraint x[6]  in {1, 3, 4, 5}; % J6
constraint x[7]  in {2, 4, 6};    % J7
constraint x[8]  in {3, 4};       % J8
constraint x[9]  in {2, 4, 5};    % J9
constraint x[10] in {1, 3, 4};    % J10
constraint x[11] in {5, 6};       % J11
constraint x[12] in {1, 4};       % J12
constraint x[13] in {1, 2, 3, 6}; % J13
constraint x[14] in {4, 6};       % J14
constraint x[15] in {3, 4};       % J15
constraint x[16] in {3, 4};       % J16
constraint x[17] in {1, 2, 3};    % J17
constraint x[18] in {2, 4, 5, 6}; % J18

% Line capacities: M1 = 3 jobs, M2..M6 <= 4 jobs
constraint sum(j in JOBS)(bool2int(x[j] == 1)) == 3;
constraint forall(m in 2..num_lines)(
  sum(j in JOBS)(bool2int(x[j] == m)) <= 4
);

% Conflict pairs (cannot be on the same line)
constraint x[4]  != x[9];  % J4 != J9
constraint x[12] != x[5];  % J12 != J5
constraint x[12] != x[7];  % J12 != J7
constraint x[13] != x[6];  % J13 != J6
constraint x[14] != x[2];  % J14 != J2

% Precedence / line-index ordering constraints
constraint x[10] < x[16];  % J10 < J16
constraint x[3]  < x[11];  % J3 < J11
constraint x[6]  < x[18];  % J6 < J18
constraint x[10] < x[7];   % J10 < J7

var int: total_cost = sum(j in JOBS)(cost[j, x[j]]);

solve minimize total_cost;

output [
  "FG-7FA9AFB047 objective=", show(total_cost), "\n",
  "assignment=", show(x), "\n"
];
