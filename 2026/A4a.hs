import Control.Monad
import Data.List
import Data.List.Split
import Data.Maybe
import qualified Data.Char as C
import qualified Data.Map as Map
import qualified Data.Set as Set
import Debug.Trace

------
iread :: String -> Int
iread = read

do2 f g x = (f x, g x)

answer :: (Show a) => (String -> a) -> IO ()
answer f = interact $ (++"\n") . show . f

ord0 c = C.ord c - C.ord 'a'
chr0 i = C.chr (i + C.ord 'a')
incletter c i = chr0 ((ord0 c + i) `mod` 26)

-- splitOn1 a b = fromJust $ stripInfix a b
-- rsplitOn1 a b = fromJust $ stripInfixEnd a b

-- pull out every part of a String that can be read in
-- for some Read a and ignore the rest
readOut :: Read a => String -> [a]
readOut "" = []
readOut s = case reads s of
  [] -> readOut $ tail s
  [(x, s')] -> x : readOut s'
  _ -> error "ambiguous parse"
ireadOut :: String -> [Int]
ireadOut = readOut

traceShow' s = traceShow s s

--------

order = "roygbv"
course = cycle order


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


parse lines = lines

solve m = sum $ map length $ map best m

main = answer $ solve . parse . lines
