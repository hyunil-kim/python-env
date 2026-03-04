#!/usr/bin/env python3
"""
로또번호 자동 생성 프로그램
1-45 사이의 서로 다른 6개 숫자를 무작위로 선택합니다.
"""

import random


def generate_lottery_numbers(count=1):
    """
    로또번호를 생성합니다.
    
    Args:
        count (int): 생성할 로또번호 세트 개수 (기본값: 1)
    
    Returns:
        list: 로또번호 세트 리스트. 각 세트는 정렬된 6개 숫자 리스트.
    """
    lottery_sets = []
    
    for _ in range(count):
        # 1-45 사이에서 중복 없이 6개 선택
        numbers = sorted(random.sample(range(1, 46), 6))
        lottery_sets.append(numbers)
    
    return lottery_sets


def print_lottery(lottery_sets):
    """로또번호를 보기 좋게 출력합니다."""
    for i, numbers in enumerate(lottery_sets, 1):
        print(f"{i}. {' '.join(f'{num:2d}' for num in numbers)}")


if __name__ == "__main__":
    import sys
    
    # 명령줄 인자로 개수 지정 가능 (기본값: 1)
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    
    print(f"🎰 로또번호 {count}개 생성\n")
    lottery_sets = generate_lottery_numbers(count)
    print_lottery(lottery_sets)
    print()
