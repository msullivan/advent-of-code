import Control.Monad
import Data.List
import Data.Maybe

------
answer :: (Show a) => (String -> a) -> IO ()
answer f = interact $ (++"\n") . show . f



unifyC '?' c = Just c
unifyC c '?' = Just c
unifyC c1 c2 | c1 == c2 = Just c1
unifyC _ _ = Nothing

unifyS s1 s2 = sequence $ zipWith unifyC s1 (s2 ++ replicate (length s1) '?')

heads = tail . reverse . map reverse . tails . reverse

unifyRepeat Nothing s = Nothing
unifyRepeat (Just key) [] = Just key
unifyRepeat (Just key) s =
  unifyRepeat (unifyS key (take n s)) (drop n s)
  where n = length key

check s n = unifyRepeat (Just (take n s)) s

best s = fromJust $ msum $ map (check s) [1..length s]


parse lines = concat lines

solve m = length $ best m

main = answer $ solve . parse . lines
