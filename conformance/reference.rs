//! Generate exact Rust subtle equality and selection results for the same public inputs.
use std::io::{self, Read};
use subtle::{Choice, ConditionallySelectable, ConstantTimeEq};

fn main() {
    let mut cases = Vec::new();
    io::stdin().read_to_end(&mut cases).unwrap();
    assert_eq!(cases.len() % 37, 0);
    for record in cases.chunks_exact(37) {
        let (a, b) = (record[0], record[1]);
        let choice = a.ct_eq(&b);
        let selected = u8::conditional_select(&a, &b, Choice::from(record[2] & 1));
        let (offset, other, count) = (record[2] as usize, record[3] as usize, record[4] as usize);
        let left = &record[5..21];
        let right = &record[21..];
        let range = left
            .get(offset..offset + count)
            .zip(right.get(other..other + count))
            .is_some_and(|(x, y)| bool::from(x.ct_eq(y)));
        println!(
            "{} {} {} {}",
            choice.unwrap_u8(),
            selected,
            usize::from(range),
            left.ct_eq(right).unwrap_u8()
        );
    }
}
