const { CardGroup, OddsCalculator } = require('poker-odds-calculator');

// Define the known player's hand
const player1Cards = CardGroup.fromString('JhJs');

// Define the board cards (if known, otherwise keep it empty for pre-flop odds)
const board = CardGroup.fromString('7d9dTs'); // Example board

// Calculate odds against an undefined number of random opponents
// The opponents' hands are represented by undefined, which means any possible hand.
const numberOfOpponents = 1; // Change this number to simulate more opponents
const opponentsHands = Array(numberOfOpponents).fill(CardGroup.fromString('..'));

const result = OddsCalculator.calculate([player1Cards, ...opponentsHands], board);

console.log(`Player's Hand: ${player1Cards.toString()}`);
console.log(`Board: ${board.toString()}`);
console.log(`Player's Equity: ${result.equities[0].getEquity()}%`);
for (let i = 1; i <= numberOfOpponents; i++) {
    console.log(`Opponent #${i} - Random hand`);
}
