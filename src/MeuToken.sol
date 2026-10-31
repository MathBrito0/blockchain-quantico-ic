// SPDX-License-Identifier: MIT

pragma solidity ^0.8.24;

import "@openzeppelin/contracts/token/ERC20/ERC20.sol";

contract MeuToken is ERC20 {
    constructor() ERC20("TokenIC", "TIC") {
        _mint(msg.sender, 1000 * 10 ** decimals());
    }
}
